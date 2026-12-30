"""What belongs to the car in the engine bay. The engine itself comes from its own file and sits on mount_engine."""
from common_inner import *
from common_wheels import solid
from car import *
from kit import *
Z_ = 'steel_zinc'
def battery():
    """12 V, 207 x 175 x 175 mm, in the back right corner; tray, clamp and leads are separate."""
    b = MB(); C = V(.343, .906, 0); z0 = .612; rbox(b, C + V(0, 0, z0 + .070), (.206, .172, .140), .006, 2, None, 'plastic_battery'); rbox(b, C + V(0, 0, z0 + .152), (.208, .174, .026), .005, 2, None, 'plastic_black'); rbox(b, C + V(0, 0, z0 + .006), (.212, .180, .014), .003, 1, None, 'plastic_battery')
    for s in (-1, 1): rbox(b, C + V(s * .055, 0, z0 + .168), (.072, .030, .008), .003, 1, None, 'plastic_black'); [lathe(b, [(.0095, 0), (.0095, .003), (.007, .0045), (0, .0045)], 12, xf(C + V(s * .055 + u * .024, 0, z0 + .171)), 'plastic_battery') for u in (-1, 0, 1)]
    for s in (-1, 1): rbox(b, C + V(s * .085, .055, z0 + .163), (.034, .040, .006), .002, 1, None, 'plastic_black'); lathe(b, [(.0100, 0), (.0086, .019), (.0076, .021), (0, .021)], 14, xf(C + V(s * .085, .055, z0 + .164)), 'lead')
    lab = MB(); plate(lab, rpoly([(-.070, -.045, .004), (.070, -.045, .004), (.070, .045, .004), (-.070, .045, .004)], .2), .0004, (), xf(C + V(0, .0862, z0 + .078), (0, 1, 0), (-1, 0, 0)), .0001, 'label_battery', False); uvfit(lab, .14, .09); b.join(lab)
    t = MB(); rbox(t, C + V(0, 0, z0 - .004), (.232, .200, .004), .001, 1, None, 'steel_black')
    for d, w in ((V(0, .100, .008), (.232, .003, .022)), (V(0, -.100, .008), (.232, .003, .022)), (V(-.116, 0, .008), (.003, .200, .022))): rbox(t, C + d + V(0, 0, z0 - .004), w, .001, 1, None, 'steel_black')
    for u in (-.08, .08): sweep(t, [C + V(u, -.100, z0 - .012), C + V(u, .060, z0 - .012), C + V(u, -.092, z0 - .110)], [(-.010, -.0015), (.010, -.0015), (.010, .0015), (-.010, .0015)], V(1, 0, 0) if False else V(0, .3, 1), mat='steel_black')
    cl = MB(); P = [C + V(-.112, .0, z0 + .020), C + V(-.112, 0, z0 + .176), C + V(-.108, 0, z0 + .180), C + V(.108, 0, z0 + .180), C + V(.112, 0, z0 + .176), C + V(.112, 0, z0 + .020)]; sweep(cl, P[1:5], [(-.012, 0), (.012, 0), (.012, .0025), (-.012, .0025)], V(0, 0, 1), mat='steel_black')
    for s in (-1, 1): tube(cl, [C + V(s * .112, 0, z0 + .004), C + V(s * .112, 0, z0 + .196)], .0028, 8, Z_)
    leads = {}; ends = dict(neg=C + V(-.085, .055, z0 + .174), pos=C + V(.085, .055, z0 + .174))
    for k, p in ends.items():
        m = MB(); lathe(m, [(.0098, -.008), (.0150, -.008), (.0158, -.006), (.0158, .006), (.0150, .008), (.0094, .008)], 16, xf(p), 'lead'); s = -1 if k == 'neg' else 1; rbox(m, p + V(0, .018, 0), (.022, .018, .014), .002, 1, None, 'lead'); col = 'cable_black' if k == 'neg' else 'cable_red'
        path = [p + V(s * -.010, .018, .002), p + V(s * -.035, .034, .006), C + V(s * .030, .100, z0 + .150), C + V(s * .055, .104, z0 + .05), C + V(s * .06, .100, z0 - .07)] if k == 'pos' else [p + V(-.008, .018, .002), p + V(-.030, .030, .000), C + V(-.125, .060, z0 + .11), C + V(-.128, -.02, z0 + .06), C + V(-.100, -.098, z0 + .02)]
        tube(m, smooth_path(path, n=22), .0052, 8, col); 
        if k == 'pos': rbox(m, p + V(-.002, .010, .012), (.040, .044, .016), .005, 2, None, 'cable_red')
        leads[k] = m
    return b, t, cl, leads, ends, C + V(-.112, 0, z0 + .182), C + V(.112, 0, z0 + .182)
def uvfit(m, w, h):
    for q in m.p:
        if q['mat'].startswith(('label', 'plate', 'face')): q['UV'] = q['UV'] / V(w, h) + .5
RX0, RX1, RY, RZ0, RZ1 = -.315, .195, 1.612, .290, .625
def radiator(low=1):
    """low: side of the lower outlet, 1 is right."""
    m = MB(); w = .034; x0, x1 = RX0 + .042, RX1 - .042
    for x, s in ((RX0 + .021, -1), (RX1 - .021, 1)): rbox(m, (x, RY, (RZ0 + RZ1) / 2), (.042, .046, RZ1 - RZ0), .012, 3, None, 'plastic_black'); rbox(m, (x - s * .020, RY, (RZ0 + RZ1) / 2), (.006, .052, RZ1 - RZ0 - .004), .002, 1, None, 'alloy_dull')
    G = np.array([[[x0, RY + s * w * .40, RZ0 + .012], [x1, RY + s * w * .40, RZ0 + .012]] for s in (-1, 1)])
    for s in (-1, 1): sheet(m, np.array([[[x, RY + s * w * .36, z] for z in (RZ0 + .008, RZ1 - .008)] for x in (x0, x1)]), V(0, s, 0), 0, 'rad_core')
    for z in np.linspace(RZ0 + .012, RZ1 - .012, 27): sheet(m, rows([(x0, RY - w * .42, z - .0014), (x1, RY - w * .42, z - .0014)], [(x0, RY - w * .46, z), (x1, RY - w * .46, z)], [(x0, RY - w * .42, z + .0014), (x1, RY - w * .42, z + .0014)]), V(0, -1, 0), 0, 'alloy_dull', 60); sheet(m, rows([(x0, RY + w * .42, z - .0014), (x1, RY + w * .42, z - .0014)], [(x0, RY + w * .46, z), (x1, RY + w * .46, z)], [(x0, RY + w * .42, z + .0014), (x1, RY + w * .42, z + .0014)]), V(0, 1, 0), 0, 'alloy_dull', 60)
    for z in (RZ0 + .004, RZ1 - .004): rbox(m, ((x0 + x1) / 2, RY, z), (x1 - x0, .040, .008), .002, 1, None, 'alloy_dull')
    for p, d in (((RX0 + .020, RY - .020, RZ1 - .055), (0, -1, 0)), ((RX1 - .003 if low > 0 else RX0 + .003, RY, RZ0 + .045), (low, 0, 0))): lathe(m, [(.0150, 0), (.0150, .022), (.0165, .026), (.0150, .030), (.0125, .030), (.0120, .004)], 16, xf(p, d), 'plastic_black')
    for x in (RX0 + .09, RX1 - .09): rbox(m, (x, RY + .006, RZ1 + .016), (.030, .010, .034), .003, 1, None, 'plastic_black'); lathe(m, [(.012, -.004), (.012, .010), (.007, .012), (0, .012)], 12, xf((x, RY, RZ0 - .006), (0, 0, -1)), 'rubber')
    lathe(m, [(.0075, 0), (.0075, .012), (.004, .013), (0, .013)], 10, xf((RX0 + .020, RY - .021, RZ0 + .03), (0, -1, 0)), 'plastic_black'); return m
FAN = V((RX0 + RX1) / 2 + .02, RY - .030, .455)
def fan():
    """Shroud with motor; the blades are separate so they can turn."""
    m = MB(); M = xf(FAN, (0, -1, 0), (1, 0, 0)); solid(m, [(.146, 0), (.149, 0), (.149, .030), (.153, .032), (.153, .035), (.144, .035), (.144, .003)], 40, M, 'plastic_black')
    for a in np.radians((20, 140, 260)): sweep(m, app(M, [(.148 * math.cos(a), .148 * math.sin(a), .030), (.09 * math.cos(a), .09 * math.sin(a), .036), (.034 * math.cos(a), .034 * math.sin(a), .036)]), [(-.007, -.002), (.007, -.002), (.007, .002), (-.007, .002)], M[:3, 2], mat='plastic_black')
    lathe(m, [(.036, .028), (.037, .032), (.037, .060), (.034, .066), (.012, .067), (.012, .071), (0, .071)], 22, M, 'steel_black')
    for a in np.radians((0, 90, 180, 270)): x, y = .165 * math.cos(a + .78) * 1.08, .165 * math.sin(a + .78) * .92; rbox(m, (x * .97, y * .97, .012), (.034, .034, .005), .002, 1, M, 'plastic_black')
    b = MB(); lathe(b, [(.030, .0), (.032, .003), (.032, .022), (.028, .026), (0, .027)], 20, M, 'plastic_black')
    for k in range(5):
        a0 = k * 2 * np.pi / 5; R = np.linspace(.030, .138, 6); G = []
        for t in np.linspace(-.5, .5, 5): ch = np.interp(R, [.03, .138], [.7, .50]); a = a0 + t * ch + .25 * (R - .03) / .108; h = .013 + t * np.interp(R, [.03, .138], [.022, .012]) + .003 * (1 - 4 * t * t); G.append(np.stack([R * np.cos(a), R * np.sin(a), h], 1))
        G = np.stack(G); sheet(b, app(M, G.reshape(-1, 3)).reshape(G.shape), M[:3, 2], .0018, 'plastic_black', 60)
    return m, b
def hose(pts, R, clamps=True, mat='rubber', n=26):
    """R: radius, or one for each of the n points."""
    m = MB(); P = smooth_path(A(pts), n=n); tube(m, P, R, 12, mat, caps=False); T, _, _ = frames(P)
    for i, k in ((0, .014), (-1, -.014)):
        r = float(np.ravel(R)[i]); q = MB(); lathe(q, [(r, 0), (r * .8, 0), (r * .8, .012)], 12, xf(P[i], T[i] if i == 0 else -T[i]), mat); q.flip(); m.join(q)
        if clamps: c = xf(P[i] + T[i] * k, T[i]); solid(m, [(r, -.0045), (r + .0014, -.0045), (r + .0014, .0045), (r, .0045)], 16, c, Z_); rbox(m, (r + .0045, 0, 0), (.008, .014, .008), .001, 1, c, Z_)
    return m
def tank_bottle(c, size, cap_r, cap_at, mat, capmat, seam=True, r=.016):
    m = MB(); rbox(m, c, size, r, 3, None, mat, 70)
    if seam: x, y, z = np.asarray(size) / 2; o = rpoly([(-x, -y, r), (x, -y, r), (x, y, r), (-x, y, r)], .2, arc=3); P = np.column_stack([o + A(c)[:2], np.full(len(o), c[2] - size[2] * .06)]); sweep(m, P, [(-.0025, -.0016), (.0025, -.0016), (.0025, .0016), (-.0025, .0016)], V(0, 0, 1), True, mat=mat)
    p = A(c) + A(cap_at); lathe(m, [(cap_r * .8, -.004), (cap_r * .8, .010)], 16, xf(p), mat); g = MB(); t = np.arange(36) / 36 * 2 * np.pi; k = 1 + .035 * np.sign(np.sin(t * 9)); G = np.stack([np.stack([p[0] + np.cos(t) * q * (k if j in (1, 2) else 1), p[1] + np.sin(t) * q * (k if j in (1, 2) else 1), 0 * t + p[2] + h], 1) for j, (q, h) in enumerate(((cap_r * .98, .006), (cap_r, .008), (cap_r, .021), (cap_r * .93, .024), (1e-9, .025)))]); sheet(g, G, ('from', p), 0, capmat, 40, cv=True); m.join(g); return m
def bottles():
    c = V(.085, .862, .728); m = tank_bottle(c, (.155, .088, .130), .024, (.035, 0, .066), 'plastic_milk', 'plastic_black'); rbox(m, c + V(0, 0, -.020), (.148, .081, .078), .013, 2, None, 'coolant'); lathe(m, [(.007, 0), (.007, .018), (.0082, .020), (.007, .023), (.005, .023)], 10, xf(c + V(-.04, .044, .050), (0, 1, 0)), 'plastic_milk'); lathe(m, [(.010, 0), (.010, .022), (.0115, .024), (.010, .027), (.007, .027)], 12, xf(c + V(.0, .044, -.050), (0, 1, 0)), 'plastic_milk')
    for s in (-1, 1): rbox(m, c + V(s * .086, -.036, .030), (.020, .004, .026), .001, 1, None, 'plastic_milk')
    w = tank_bottle(V(-.432, 1.555, .560), (.098, .125, .190), .022, (.010, .0, .096), 'plastic_milk', 'cap_blue', r=.018); rbox(w, (-.432, 1.555, .535), (.092, .119, .130), .016, 2, None, 'washer_fluid'); lathe(w, [(.012, 0), (.013, .004), (.013, .040), (.010, .044), (0, .044)], 14, xf((-.432, 1.488, .490), (0, -1, .1)), 'plastic_black'); return m, w
def brakes():
    m = MB(); c = V(-.335, .806, .668); M = xf(c, (0, 1, 0), (1, 0, 0)); lathe(m, [(.045, -.004), (.098, .0), (.103, .004), (.103, .030), (.108, .032), (.108, .037), (.103, .039), (.100, .058), (.080, .072), (.050, .080), (.030, .084), (0, .084)], 36, M, 'steel_black')
    lathe(m, [(.026, .080), (.026, .090), (.017, .094), (.017, .200), (.013, .204), (.010, .212), (0, .212)], 18, M, 'alloy_cast'); rbox(m, (0, 0, .088), (.092, .030, .010), .004, 2, M, 'alloy_cast')
    lathe(m, [(.009, 0), (.009, .016), (.0065, .018), (.0065, .030), (0, .030)], 12, M @ xf((.055, .055, .066), (.3, .3, 1)), 'plastic_black'); t = tank_bottle(c + V(0, .148, .050), (.056, .092, .046), .019, (0, .0, .022), 'plastic_milk', 'cap_yellow', r=.012); rbox(t, c + V(0, .148, .042), (.051, .087, .026), .010, 2, None, 'brake_fluid')
    for y in (.125, .172): lathe(t, [(.008, 0), (.008, .022)], 10, xf(c + V(0, y, .012)), 'plastic_milk')
    for y, x in ((.120, 1), (.165, 1), (.185, -1)): pass
    for k, (y, e) in enumerate(((.118, V(-.30, .802, .42)), (.168, V(-.29, .802, .42)))): p = c + V(.018, y, 0); lathe(m, [(.006, 0), (.006, .008), (.0035, .009)], 8, xf(p, (1, 0, 0)), 'brass'); tube(m, smooth_path([p + V(.006, 0, 0), p + V(.020, 0, -.006), p + V(.030, -.02, -.030), V(e[0] + .02, .86 + k * .01, .53), V(e[0], .815, .47), e], n=18), .0024, 6, 'brake_line')
    return m, t, c
def fusebox():
    m = MB(); c = V(-.605, .905, .741); M = xf(c, (0, 0, 1)); rbox(m, (0, 0, .014), (.115, .160, .032), .006, 2, M, 'plastic_black'); rbox(m, (0, 0, .040), (.108, .152, .022), .007, 2, M, 'plastic_black')
    for y in (-.05, 0, .05): rbox(m, (0, y, .052), (.082, .010, .003), .001, 1, M, 'plastic_black')
    for s in (-1, 1): rbox(m, (0, s * .080, .026), (.024, .006, .024), .002, 1, M, 'plastic_black')
    for i in range(3): rbox(m, (.020 + 0, .108 + i * .034, .018), (.028, .028, .036), .003, 1, M, ('steel_zinc', 'plastic_black', 'plastic_black')[i])
    return m
def harness(ends=None):
    """Taped loom along the walls with clips, plugs and branches, plus cables that belong to the body. ends: the four that run to the engine, {plug, vacuum, speedo, strap}, as points in this car."""
    E_ = ends or dict(plug=UN.p(A([(-.10, .826, .800), (-.09, .87, .770), (-.07, .95, .700), (-.045, 1.04, .640)])), vacuum=UN.p(A([(-.26, .822, .72), (-.18, .86, .74), (-.06, .95, .72), (.02, 1.02, .68)])), speedo=UN.p(A([(-.12, .804, .60), (-.12, .86, .60), (-.16, .98, .53), (-.20, 1.08, .46)])), strap=UN.p(A([(.20, .818, .53), (.21, .87, .51), (.22, .98, .44)]))); Q = lambda k, n: smooth_path(A(E_[k]), n=n)
    m = MB(); T = 'tape_black'; zt = lambda y: zs(y) - .030
    def P(*p, n=30):          # along the shelf it lies on the metal, wherever that is in this car
        q = UN.p(A(p, float)); p = A(p, float); k = (np.abs(p[:, 0]) > .53) & (p[:, 1] > np.where(p[:, 0] > 0, .90, .97)) & (p[:, 1] < 1.57); q[k, 2] = zt(q[k, 1]) + .0085; return smooth_path(q, n=n)
    tube(m, P((-.60, .985, .735), (-.585, 1.06, .738), (-.625, 1.15, .738), (-.630, 1.25, .730), (-.60, 1.40, .722), (-.585, 1.56, .716), (-.560, 1.625, .690), (-.50, 1.640, .650), n=34), .0085, 8, T); tube(m, P((-.500, 1.625, .655), (-.36, 1.632, .662), (0, 1.640, .660), (.36, 1.632, .662), (.50, 1.625, .655), n=24), .0060, 7, T)
    tube(m, P((-.55, .845, .770), (-.40, .825, .800), (-.15, .820, .805), (.10, .822, .812), (.24, .822, .800), (.40, .815, .806), (.480, .84, .775), (.55, .92, .738), (.60, 1.02, .734), n=40), .0078, 8, T); g_ = P((.55, .92, .738), (.60, 1.02, .734), n=4)[-1]; lathe(m, [(.0080, .010), (.0125, .008), (.0165, .001), (.0165, -.006)], 14, xf(V(g_[0], g_[1], float(zt(g_[1]))), (0, 0, 1)), 'rubber'); tube(m, [g_, V(g_[0] + .004, g_[1] + .012, float(zt(g_[1])) + .004), V(g_[0] + .005, g_[1] + .014, float(zt(g_[1])) - .012)], .0078, 8, T); tube(m, P((-.605, .845, .755), (-.585, .835, .765), (-.55, .845, .770), n=6), .0080, 8, T)
    tube(m, Q('plug', 16), .0055, 7, T); rbox(m, UN.v(-.043, 1.050, .632) if ends is None else ends['plug'][-1], (.022, .030, .018), .003, 1, None, 'plastic_black')
    (ax, az), (bx, bz) = LAMPS; y_ = FR.y
    for s in (-1, 1): tube(m, smooth_path(A([(s * (ax + .013), y_(1.632), az + .0285), (s * (ax + .005), y_(1.622), az + .0165), (s * ax, y_(1.630), az + .0025)]), n=7), .0035, 6, T); lathe(m, [(.024, 0), (.024, .012), (.020, .016), (0, .016)], 16, xf((s * ax, y_(1.640), az), (0, -1, 0)), 'rubber'); tube(m, smooth_path(A([(s * (bx - .12), y_(1.632), bz + .026), (s * (bx - .04), y_(1.615), bz + .018), (s * bx, y_(1.610), bz + .002)]), n=7), .0032, 6, T); rbox(m, (s * bx, y_(1.610), bz), (.022, .020, .022), .003, 1, None, 'plastic_black')
    for y in (1.02, 1.32, 1.50): rbox(m, (UN.x(-.60 if y > 1.3 else -.59), UN.y(y), float(zt(UN.y(y))) + .012), (.030, .012, .012), .003, 1, None, 'plastic_black')
    for x in (-.30, 0, .30): rbox(m, UN.v(x, .812, .803), (.012, .022, .022), .003, 1, None, 'plastic_black')
    # ground strap, vacuum hose to the servo, speedometer cable
    tube(m, Q('vacuum', 16), .0058, 8, 'rubber'); tube(m, Q('speedo', 16), .0040, 6, 'rubber')
    sweep(m, Q('strap', 10), [(-.006, -.0012), (.006, -.0012), (.006, .0012), (-.006, .0012)], V(1, 0, 0), mat='copper'); return m
def horn():
    m = MB(); M = xf((.300, 1.690, .435), (0, 1, 0)); lathe(m, [(0, -.030), (.020, -.030), (.022, -.026), (.022, -.008), (.040, -.004), (.044, .0), (.044, .006), (.040, .009), (.012, .012), (0, .012)], 24, M, 'steel_black'); rbox(m, (0, .055, -.012), (.018, .050, .003), .001, 1, M, Z_); return m
def stay():
    """Hood stay lying on the slam panel; turns round its left end."""
    m = MB(); a = FR.v(.640, 1.632, .706); a[2] = max(a[2], float(zs(a[1])) - .030 + .0125); tube(m, smooth_path([a + V(0, .012, 0), a, a + V(-.02, -.002, 0), FR.v(.30, 1.652, .706), FR.v(0, 1.660, .706), FR.v(-.060, 1.659, .706), FR.v(-.072, 1.659, .700), FR.v(-.080, 1.659, .706)], n=22), .0032, 7, Z_); rbox(m, a + V(0, .004, -.008), (.020, .024, .008), .002, 1, None, 'plastic_black'); c = MB(); rbox(c, FR.v(-.030, 1.660, .702), (.014, .016, .016), .003, 1, None, 'plastic_black')
    for x in (FR.x(-.325), FR.x(.325)):                                                    # rubber stops the hood rests on, screwed into the slam panel
        zs_ = FR.z(.688); y = float(FRONT(x, FR.z(.70))) - .022 - .060; h = float(HOOD(np.array([[x, y]]), -.0152)[0][0][2]) - zs_ - .0015; lathe(c, [(.0055, 0), (.0055, h - .020), (.0125, h - .018), (.0140, h - .005), (.0105, h), (0, h)], 12, xf((x, y, zs_)), 'plastic_black', ang=40)
    return m, c, a
def heater_hoses():
    return {'part_hose_heater': MB().join(hose([(.12, .806, .640), (.12, .85, .640), (.125, .90, .618), (.14, .98, .60)], .0105, n=14)).join(hose([(.17, .806, .640), (.17, .85, .640), (.180, .90, .610), (.205, .98, .575)], .0105, n=14))}
def mounts():
    """Brackets on the body that the engine mounts bolt to."""
    m = MB(); rbox(m, (-.436, 1.286, .436), (.040, .080, .040), .005, 2, None, 'steel_black'); plate(m, rpoly([(-.050, -.035, .012), (.050, -.035, .012), (.050, .035, .012), (-.050, .035, .012)], .1), .005, [circle2((0, 0), .008, 12)], xf((-.405, 1.286, .456)), .001, 'steel_black')
    plate(m, rpoly([(-.045, -.03, .01), (.045, -.03, .01), (.045, .03, .01), (-.045, .03, .01)], .1), .005, [circle2((0, 0), .008, 12)], xf((-.310, .985, .226)), .001, 'steel_black')
    # right side: a pressed arm from the front rail to the mount at the back of the block
    sweep(m, [(.446, 1.112, .404), (.405, 1.112, .406), (.340, 1.115, .412), (.282, 1.118, .414)], rpoly([(-.020, -.027, .005), (.020, -.027, .005), (.020, .027, .005), (-.020, .027, .005)], .1, arc=2), V(0, 0, 1), mat='steel_black', scale=np.stack([np.linspace(1.15, .85, 4), np.linspace(1.2, .8, 4)], 1)); rbox(m, (.276, 1.118, .414), (.014, .044, .046), .003, 1, None, 'steel_black')
    F_ = xf((.4446, 1.112, .408), (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.044, -.040, .01), (.044, -.040, .01), (.044, .040, .01), (-.044, .040, .01)], .1), .004, (), F_, .001, 'steel_black')
    for u, v in ((-.034, .028), (.034, .028), (-.034, -.028), (.034, -.028)): hexhead(m, F_ @ xf((u, v, .004)), .013, .007, 'steel_zinc', False)
    return m
def stickers():
    m = MB(); M = xf(FR.v(-.23, 1.702, .6895), (0, 0, 1), (1, 0, 0)); 
    plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), M, .0001, 'label_vin', False); uvfit(m, .11, .028)
    # tire pressures on the driver's door post
    J = jamb_at(DR.y(-.60), DR.z(.735), .0435); J = np.diag([-1, 1, 1, 1.]) @ J; J = xf(J[:3, 3], J[:3, 2], (1, 0, 0)); q = MB(); plate(q, rpoly([(-.0125, -.022, .002), (.0125, -.022, .002), (.0125, .022, .002), (-.0125, .022, .002)], .2), .0003, (), J, .0001, 'label_notes', False)
    for k in q.p: k['UV'] = np.stack([k['UV'][..., 1], -k['UV'][..., 0]], -1)
    note_uv(q, .044, .025, 1); m.join(q); return m
