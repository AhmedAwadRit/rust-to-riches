"""Outside fittings of the Quarry: the Stallard face set higher, flat glass, black steel bumpers, hinges you can see, the spare wheel's carrier."""
import hauler_trim as T
from hauler_trim import *
from hauler_kin import *
from car import *
from kit import *
LOOK = dict(T.LOOK, dash_enamel=dict(c=(.355, .300, .190), r=.42))                                              # the same brown inside as the Hauler
BL, ZN = 'steel_black', 'steel_zinc'; f_ = V(-1, 1, 1)
WIPERS = dict(l=((-.40, 1.256), ((-.640, 1.300), (-.130, 1.284))), r=((.13, 1.256), ((-.100, 1.306), (.410, 1.292))))
TL = lambda x, z, off=0: on(TAIL, (x, z), off, V(1, 0, 0))
def bumpers():
    """Front: one straight channel with its ends turned in and two hooks. Rear: the same channel, lower, with a step. Both painted black."""
    P = bumper_line(True, 1.700, .66, .055); fr, F = steel(P, [(-.060, .738), (-.040, .748, .006), (-.006, .748, .010), (.0, .738, .006), (.0, .706, .004), (-.012, .694, .004), (-.012, .634, .004), (.0, .622, .004), (.0, .590, .006), (-.006, .580, .010), (-.052, .580)], True, mat=BL); fr.join(shelf(P, 1.704, .7385))
    for s in (-1, 1):
        y = float(FRONT(.39, .66)) + BUMP[0]
        for z in (.605, .723): hexhead(fr, xf(V(s * .39, y - .001, z), (0, 1, 0)), .022, .010, ZN, True)
        M = xf(V(s * .39, y - .012, .664), (0, 1, 0), (1, 0, 0)); rbox(fr, (0, 0, .005), (.074, .046, .010), .002, 1, M, ZN); tube(fr, app(M, smooth_path(A([(-.020, 0, .008), (-.022, 0, .038), (0, 0, .060), (.022, 0, .038), (.020, 0, .008)]), n=13)), .0085, 9, BL)      # rings to pull it out again
    P = bumper_line(False, -1.700, .66, .055); re, R = steel(P, [(-.056, .688), (-.036, .698, .006), (-.006, .698, .010), (.0, .688, .006), (.0, .580, .006), (-.006, .570, .010), (-.052, .570)], False, mat=BL); re.join(shelf(P, -1.704, .6885)); y = float(REAR(0, .66)) - BUMP[1]
    for i in range(4): rbox(re, (0, y + .012 + i * .017, .7000), (.62, .0085, .006), .0022, 1, None, RU)
    for s in (-1, 1):
        for z in (.600, .668): hexhead(re, xf(V(s * .39, y + .001, z), (0, -1, 0)), .022, .010, ZN, True)
    lathe(re, [(.020, .694), (.020, .706), (.0115, .711), (.0115, .724), (.0195, .732), (.0250, .745), (.0245, .756), (.0180, .767), (.0085, .7715), (0, .772)], 18, xf(V(-.46, y + .034, 0)), 'chrome'); return fr, re
def glass():
    g = {}; s = {}; m = MB(); L = screen_loop(.010); g['windshield'] = pane(SCREEN, L, W(-.70, .70, 9), W(1.28, 1.76, 5), .0055, -.0035); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['windshield'] = m
    bw = ccw(back_window()); g['rear'] = pane(TAIL, offset2(bw, .006), W(-.45, .45, 9), W(1.30, 1.66, 5), .004, -.004); m = MB(); on_chart(m, TAIL, bw, SEALP(.0115, .0065), .0005, True); s['rear'] = m
    qw = ccw(quarter_window()); g['quarter'] = pane(SIDE, offset2(qw, .006), W(-1.45, -.54, 11), W(1.30, 1.68, 5), .004, -.004); m = MB(); on_chart(m, SIDE, qw, SEALP(.0115, .0065), .0005, True); s['quarter'] = m
    dw = ccw(door_window()); g['door'] = pane(SIDE, offset2(dw, -.006), W(-.28, .58, 11), W(1.27, 1.70, 5), .004, -.013); m = MB(); on_chart(m, SIDE, offset2(dw, .002), rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True)
    z0 = 1.236; y0, y1 = dw[np.abs(dw[:, 1] - z0) < .010, 0].max(), YE + .050; y = W(y0 + .004, y1 - .004, 10); on_chart(m, SIDE, np.stack([y, 0 * y + z0 - .001], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2))
    v = y0 - .190; top = dw[(np.abs(dw[:, 0] - v) < .04) & (dw[:, 1] > 1.5), 1].mean(); on_chart(m, SIDE, np.stack([W(v, v - .010, 6), W(z0, top + .004, 6)], 1), rpoly([(-.010, -.014), (-.010, -.002, .003), (.010, -.002, .003), (.010, -.014)], .1, arc=2), -.004); s['door'] = m; return g, s
def cowl():
    """Air intake between hood and windshield, with slots."""
    m = MB(); zw = 1.2475; X = .717; g = W(-X, X, 31); x = np.sort(np.r_[g, -.7050, -.7040, .7040, .7050]); yf = np.where(np.abs(x) < .7045, WS(x, zw) - .002, glass_foot(x, -.001)); yb = np.where(np.abs(x) < HX, HOOD_BACK(x) - .0045, .7845); H_ = []
    for c in np.r_[np.arange(-.60, -.17, .043), np.arange(.17, .62, .043)]: a = (HOOD_BACK(c) + float(glass_foot(A([c]))[0])) / 2 + .001; H_.append(rpoly([(c - .015, a - .0110, .003), (c + .015, a - .0110, .003), (c + .015, a + .0125, .003), (c - .015, a + .0125, .003)], .1, arc=2))
    panel(m, HOOD.shifted(-.004), [(np.stack([x, yf], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], yb[::-1]], 1), edge(gap=0, r=.003, fold=.022))], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=g[1:-1], vs=[lambda w: glass_foot(w, .0030), lambda w: glass_foot(w, -.0010), lambda w: glass_foot(w, -.0040)], cell=.03, mat=PB)
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, float(glass_foot(A([a]), .004)[0]), k)]]), -.017)[0][0] for k in (0, 1)] for a in W(-.64, .64, 13)]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    for x_ in (-.27, .27): J = on(HOOD, (x_, HOOD_BACK(x_) - .015), -.004, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, PB); rbox(m, (0, -.0060, .0040), (.006, .003, .0025), .0008, 1, J, 'black_void')
    return m
# ---------------------------------------------------------------- hinges and latches you can see
DZ = .765, 1.082                                                # hinges of the doors, heights
def barrel(m, c, h=.062, r=.0085, mat=BL):
    """Upright pin in three knuckles round c."""
    for a, b in ((-.5, -.18), (-.16, .16), (.18, .5)): lathe(m, [(0, a * h), (r, a * h), (r, b * h), (0, b * h)], 14, xf(c), mat)
    lathe(m, [(0, -h * .5 - .003), (r * .55, -h * .5 - .003), (r * .55, h * .5 + .003), (r * .3, h * .5 + .005), (0, h * .5 + .005)], 10, xf(c), ZN); return m
def strap(m, P, N, w, t=.005, mat=BL):
    """Leaf lying on the body along P with normals N; w its half width at each point."""
    D = unit(np.gradient(P, axis=0)); U = unit(np.cross(N, D)); s = np.linspace(-1, 1, 5); q = lambda h: np.stack([P + U * (k * w)[:, None] + N * h for k in s], 1); a, b = q(t), q(-.002); g = MB(); grid(g, a, mat=mat); face(g.p[-1], N[len(N) // 2]); m.join(g)
    for i, j in ((0, U), (-1, U)): e = MB(); grid(e, np.stack([a[:, i], b[:, i]]), mat=mat); m.join(fixn(e, j[len(j) // 2] * (1 if i else -1)))
    for i, sg in ((0, -1), (-1, 1)): e = MB(); grid(e, np.stack([a[i], b[i]]), mat=mat); m.join(fixn(e, D[i] * sg))
    return m
def door_hinges(pin):
    """Right side: -> leaves on the fender, leaves on the door with the pins. pin is the axis (x, y)."""
    a, b = MB(), MB()
    for z in DZ:
        c = V(pin[0], pin[1], z); barrel(b, c)
        for m, y0, y1, h in ((a, YD + .012, YD + .066, .017), (b, YD - .012, YD - .098, .019)):
            y = np.linspace(y0, y1, 7); P, N = SIDE(np.stack([y, 0 * y + z], 1), .0004); w = np.interp(np.linspace(0, 1, 7), [0, .5, 1], [h, h, h * .62]); strap(m, P, N, w); q = V(lerp(P[0][0], c[0], .5) + .003, (y0 + c[1]) / 2, z); rbox(m, q, (.014, abs(y0 - c[1]) + .012, h * 1.1), .003, 1, None, BL)
            for t in ((.35, .82) if m is b else (.55,)): i = t * 6; p = lerp(P[int(i)], P[min(int(i) + 1, 6)], i % 1); hexhead(m, xf(p + N[int(i)] * .005, N[int(i)]), .010, .005, ZN, True)
    return a, b
GZ = .800, 1.130                                                # hinges of the rear door
def gate_hinges():
    """Long straps: they carry the spare wheel. -> on the body, on the door"""
    a, b = MB(), MB(); hx, hy, _ = HINGE_HATCH
    for z in GZ:
        c = V(hx, hy, z); barrel(b, c, .078, .0105)
        for m, x0, x1, h in ((a, hx - .012, hx - .040, .026), (b, hx + .012, hx + .270, .024)):
            x = np.linspace(x0, x1, 9); P, N = TAIL(np.stack([x, 0 * x + z], 1), .0006); strap(m, P, N, np.interp(np.linspace(0, 1, 9), [0, .3, 1], [h, h, h * .55]), .006); rbox(m, ((x0 + hx) / 2, lerp(P[0][1], hy, .5), z), (abs(x0 - hx) + .016, abs(hy - P[0][1]) + .010, h * 1.0), .003, 1, None, BL)
            for t in ((.25, .55, .88) if m is b else (.7,)): i = t * 8; p = lerp(P[int(i)], P[min(int(i) + 1, 8)], i % 1); hexhead(m, xf(p + N[int(i)] * .006, N[int(i)]), .012, .006, ZN, True)
    return a, b
SPARE = V(.085, -1.978, 1.105)                                  # middle of the spare wheel
def carrier():
    """Pressed cone on the rear door with three studs; the wheel is bolted to it from outside."""
    m = MB(); y0 = float(TAIL(np.array([[SPARE[0], SPARE[2]]]))[0][0, 1]); d = y0 - SPARE[1]; M = xf(V(SPARE[0], y0, SPARE[2]), (0, -1, 0), (1, 0, 0)); h = d - .0405                # the wheel's disc sits .0405 outboard of its center, and it hangs with its outboard side to the rear
    lathe(m, [(.190, .001), (.186, .008), (.170, .010), (.150, .018), (.105, h + .078 - .006), (.096, h + .078), (0, h + .078)], 32, M, BL, ang=34)
    for i in range(6): t = i * np.pi / 3 + .3; hexhead(m, M @ xf((.178 * math.cos(t), .178 * math.sin(t), .0085)), .012, .006, ZN, True)
    return m
def gate_handle():
    """Turning handle on the right with its rod guide, on the rear door."""
    m = MB(); M = TL(.520, .905); rbox(m, (0, 0, .004), (.050, .110, .008), .003, 2, M, BL); lathe(m, [(.017, .008), (.017, .018), (.012, .024), (0, .024)], 16, M @ xf(V(0, .020, 0)), ZN); f = MB(); bar_ = smooth_path(app(M, A([(0, .020, .026), (-.010, .012, .034), (-.045, .004, .038), (-.085, .000, .036)])), n=9); sweep(f, bar_, rpoly([(-.009, -.0045, .004), (.009, -.0045, .004), (.009, .0045, .004), (-.009, .0045, .004)], .1, arc=3), M[:3, 1], mat='chrome'); lathe(m, [(.0075, .008), (.0075, .011), (0, .0115)], 12, M @ xf(V(0, -.030, 0)), 'chrome'); return m, f, app(M, A([(0, .020, .026)]))[0]
def vents():
    """Three slots with hoods in the rear pillar: the air that comes in under the windshield goes out here."""
    m = MB(); w = lambda z: -1.538 + .300 * (z - 1.262)
    o = rpoly([(w(1.335) - .038, 1.335, .010), (w(1.335) + .038, 1.335, .010), (w(1.545) + .038, 1.545, .010), (w(1.545) - .038, 1.545, .010)], .02); panel(m, SIDE.shifted(.0035), ccw(o), e=edge(gap=0, r=.0025, fold=.005), mat=PB, cell=.03)
    for z in np.linspace(1.365, 1.515, 6): u = np.linspace(w(z) - .029, w(z) + .029, 5); on_chart(m, SIDE, np.stack([u, 0 * u + z], 1), rpoly([(-.0065, .0025), (-.004, .0095, .002), (.007, .0040, .001), (.007, .0025)], .1, arc=2), .001)
    return m
def plates():
    """-> plate, frame and place: front on the bumper, rear on the bumper left of the middle"""
    R = []
    for M in (xf(V(0, float(FRONT(0, .66)) + BUMP[0] + .006, .664), (0, 1, 0), (-1, 0, 0)), xf(V(0, float(REAR(0, .66)) - BUMP[1] - .005, .634), (0, -1, 0), (1, 0, 0))):
        m = MB(); sq = lambda w, h, r: rpoly([(-w, -h, r), (w, -h, r), (w, h, r), (-w, h, r)], .3, arc=3); plate(m, sq(.260, .055, .008), .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        fr = MB(); plate(fr, sq(.268, .063, .012), .006, [sq(.2595, .0545, .008)], M @ xf(V(0, 0, -.0035)), .001, PB, False); [lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), ZN) for x in (-.19, .19)]; R.append((m, fr, M))
    return R
def signs():
    y = float(FACE(np.array([[0, .986]]))[0][0, 1]); o = dict(front=anvil(xf(V(0, y - .008, .986), (0, 1, 0), (-1, 0, 0)), .112)); o['rear'] = word('STALLARD', TL(-.215, 1.213, .0004), .030, 'chrome', .003, 1.25)
    M = on(SIDE, (.965, 1.078), .0004, V(0, 1, 0)); r = word('QUARRY', M, .034, 'chrome', .003, 1.25); F = np.diag([-1., 1, 1, 1]); L = F @ M; L[:3, 0] *= -1; o['side_r'], o['side_l'] = r, word('QUARRY', L, .034, 'chrome', .003, 1.25); return o
def everything(pin):
    o = {}; o.update(lamps_front((.755, 1.655, .985))); o.update(lamps_rear(SIDE, w_back, .690, -.002, (.752, -1.735))); o['grille'] = grille(); o['front'], o['rear'] = bumpers(); o['g'], o['s'] = glass(); o['drip'] = drip(); o['handle'], o['flap'] = handle((-.430, .775)); [q.update(mat='chrome') for q in o['flap'].p]
    o['mirror'], o['mirror_glass'], o['mirror_at'] = mirror((.985, .465, 1.415), ((.515, 1.095), (.355, 1.095))); o['cowl'] = cowl(); o['w1'] = wiper(*WIPERS['l']); o['w2'] = wiper(*WIPERS['r']); o['plates'] = plates(); o['aerial'] = whip((.752, .872)); o['signs'] = signs(); o['dh'] = door_hinges(pin); o['gh'] = gate_hinges(); o['carrier'] = carrier(); o['ghandle'] = gate_handle(); o['vents'] = vents(); return o
