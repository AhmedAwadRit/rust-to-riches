"""What the skin of the Nonna hides: trunk tub in the nose, front bulkhead, floor with tunnel, seat pan over the gearbox, engine bay in the tail, wheel housings, frames of both lids.
Door shuts, door frames, locks and sills are the shared ones. Right side is drawn, left side mirrored, where a function says so."""
import common_inner as I
from common_inner import *
from nonna_numbers import *
from nonna_shape import body, HATCH, HOOD, REAR, FRONT, RW, WS, H, zs, smooth_side, hood_outline, hatch_loop
W = np.linspace; WL = .405                                     # inner side of both wheel housings, half width of trunk and engine bay
FL, TF = .196, .322                                            # cabin floor, trunk floor
WELL_C, WELL_RR, WELL_Z = (0, 1.085), .283, .2905              # spare wheel well
TOW, TR, TZ = (.444, .918), .074, .6955                        # strut tower: axis, radius, top
PAN, FW, SHELF = .470, -.952, .868                             # seat pan, rear bulkhead at the pan, parcel shelf
LEDGE = .427                                                   # top of the rails in the engine bay
def deep(ch, o, d): P, N = ch(o); return P - N * (A(d)[..., None] if np.ndim(d) else d)
def loop_ds(o, ds): return resample(np.vstack([o, o[:1]]), ds)[:-1]
def gutter_rows(ch, o, prof): return [deep(ch, offset2(o, i), d) for i, d in prof]
GUT = [(.0005, .019), (.0005, .033), (.0040, .036), (.0130, .036), (.0150, .030), (.0250, .030), (.0280, .034)]
def bulb(ch, o, i=.0200, d=.0300):
    m = MB(); q = offset2(o, i); P, N = ch(q); P = P - N * d; T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); S_ = np.cross(N, T); a = np.arange(8) / 8 * 2 * np.pi; c, s = .0062 * np.cos(a), .0056 * np.sin(a) + .0052; G = P[:, None] + S_[:, None] * c[None, :, None] + N[:, None] * s[None, :, None]; grid(m, G, cu=True, cv=True, mat='rubber', ang=70); return fix_tube(m, P + N * .005)
def fix_tube(m, C):
    """Turns a closed tube so that it looks away from its middle line C."""
    q = m.p[0]; x = q['P'][q['F'][0]]; n = np.cross(x[1] - x[0], x[-1] - x[0]); c = C[np.argmin(((C - x.mean(0)) ** 2).sum(1))]
    return m if n @ (x.mean(0) - c) > 0 else m.flip()
def tub_xy(o):
    """The trunk box under the hood opening, point by point."""
    x, y = o[:, 0], o[:, 1]; t = np.clip((y - .675) / .698, 0, 1); return np.stack([x * lerp(.398 / .432, 1.02, t), lerp(.640, 1.388, t)], 1)
def trunk():
    m, u, r = MB(), MB(), MB(); o = loop_ds(ccw(hood_outline(.03)), .034); R = gutter_rows(HOOD, o, GUT); b = tub_xy(o); top = R[-1]; zt = top[:, 2]
    def at(z, k): return np.column_stack([lerp(top[:, :2], b, k), z])
    z1 = zt - .030; k = [at(z1, .55), at(zt - .070, .95), at(lerp(zt - .070, TF + .10, .5), 1), at(0 * zt + TF + .10, 1), at(0 * zt + TF + .022, 1)]; n2 = normals2(b); cor = [np.column_stack([b + n2 * i, 0 * zt + TF + h]) for i, h in ((.0045, .009), (.0130, .0020), (.0210, 0))]
    sheet(m, rows(*R, *k, *cor), ('to', V(0, 1.0, .56)), 0, PB, 40, cv=True); sheet(u, rows(*[q - np.column_stack([n2 * .0018, 0 * zt]) for q in (k[1], k[3], k[4])], *[c - np.column_stack([n2 * .0012, 0 * zt + .0018]) for c in cor]), ('from', V(0, 1.0, .56)), 0, PU, 40, cv=True)
    # floor with the round well
    f = b + n2 * .0210; well = circle2(WELL_C, WELL_RR + .012, 44); beads = lambda ab: .0045 * sum((1 - sstep((np.abs(np.abs(ab[:, 0]) - c) - .008) / .008)) * sstep((ab[:, 1] - .665) / .02) * sstep((.80 - ab[:, 1]) / .02) for c in (.06, .17, .28))
    F = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], TF + beads(ab)], 1), 1); _, N = F(np.array([[.30, .72]])); F.sign = 1 if N[0][2] > 0 else -1; panel(m, F, f, [(well, BUTT)], us=np.sort(np.r_[[s * (c + d) for s in (-1, 1) for c in (.06, .17, .28) for d in (-.016, -.008, .008, .016)], W(-.36, .36, 5)]), vs=np.r_[.665, .685, .73, .78, .80, W(.86, 1.34, 8)], cell=.05, clear=.25, e=BUTT, mat=PB)
    G = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], 0 * ab[:, 0] + TF], 1), F.sign); panel(u, Rev(G, .0018), f, [(well, BUTT)], cell=.09, clear=.25, e=BUTT, mat=PU)
    pr = [(WELL_RR + .012, TF), (WELL_RR + .004, TF - .003), (WELL_RR, TF - .010), (WELL_RR - .002, WELL_Z + .010), (WELL_RR - .010, WELL_Z + .001), (WELL_RR - .022, WELL_Z), (.120, WELL_Z), (.108, WELL_Z + .006), (.045, WELL_Z + .006), (0, WELL_Z + .006)]; X = xf((*WELL_C, 0))
    for mb, dz, d, mt in ((m, 0, 1, PB), (u, -.0018, -1, PU)): g = MB(); lathe(g, [(q, z + dz) for q, z in pr], 44, X, mt, ang=44); fixdir(g, V(0, 0, d)); mb.join(g)
    lathe(m, [(.011, -.004), (.011, .030), (.0075, .032), (.0075, .070), (0, .071)], 12, xf((*WELL_C, WELL_Z + .006)), 'steel_zinc')                          # stud that holds the spare
    # strut towers, their plates and nuts
    for s in (-1, 1):
        c = V(s * TOW[0], TOW[1], 0); tw = MB(); lathe(tw, [(TR + .030, TF), (TR + .024, TF + .018), (TR + .015, TF + .075), (TR + .009, TF + .17), (TR + .0075, .586), (TR + .006, TZ - .055), (TR + .006, TZ - .050), (TR, TZ - .044), (TR, TZ - .012), (TR - .004, TZ - .003), (TR - .013, TZ), (.046, TZ), (.041, TZ - .003), (.018, TZ - .003), (0, TZ - .003)], 30, xf(c), PB); m.join(split(tw, lambda q: (np.abs(q[:, 0]) > WL) & (np.hypot(q[:, 1] - YF, q[:, 2] - ARCH_Z) < RA))[1]); t = MB(); lathe(t, [(TR - .002, .50), (TR - .002, TZ - .014), (TR - .014, TZ - .003), (.030, TZ - .003)], 30, xf(c), PU); fixin(t, c); u.join(t)
        for a in (.5, 2.6, 4.7): hexhead(m, xf(c + V(.031 * math.cos(a), .031 * math.sin(a), TZ - .003)), .013, .008, 'steel_zinc', True)
    r.join(bulb(HOOD, o))
    # latch in the middle of the front edge, two bump stops
    M = rim(HOOD, (0, 1.373), (0, -1), .021, .030); latch_bed(m, M)
    for s in (-1, 1): Q_ = rim(HOOD, (s * .30, 1.330), (-s * .6, -.8), .030, .036); lathe(r, [(.0095, 0), (.0095, .010), (.0075, .016), (0, .017)], 12, Q_, 'rubber')
    return m, u, r
def rim(ch, ab, d, i, h):
    """Frame on a gutter: z out of the car, i inward from the gap in direction d, h below the skin."""
    P, N = ch(np.array([[ab[0] + d[0] * i, ab[1] + d[1] * i]])); return xf(P[0] - N[0] * h, N[0], (1, 0, 0))
def latch_bed(m, M):
    plate(m, rpoly([(-.038, -.020, .006), (.038, -.020, .006), (.038, .020, .006), (-.038, .020, .006)], .1), .0025, [circle2((0, 0), .0115, 16)], M, .0007, 'steel_zinc', False); lathe(m, [(0, -.010), (.0112, -.010), (.0118, .0024)], 16, M, 'black_void'); m.p[-1:] = [face(m.p[-1], M[:3, 2])]; rbox(m, (.012, .002, .0045), (.032, .008, .0026), .001, 1, M, 'steel_zinc'); [hexhead(m, M @ xf((k, 0, .0025)), .010, .005, 'steel_zinc', True) for k in (-.029, .029)]
def fixdir(g, d):
    for q in g.p: face(q, d)
    return g
def fixin(g, c):
    """Turns a round shell to look at its own axis (x, y)."""
    for q in g.p:
        x = q['P'][q['F']]; n = np.cross(x[:, 1] - x[:, 0], x[:, -1] - x[:, 0]); w = x.mean(1) - A(c)
        if (n[:, :2] * w[:, :2]).sum() - (n[:, 2] * .2).sum() * 0 > 0: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else turned(q['N'])
    return g
def arch_shell(yc, R, th, hole=None, x0=WL):
    """Shell over a wheel, seen from the wheel, with the inner side wall. hole: strut tower (x, y, r)."""
    m = MB(); xo = lambda y_, z_: smooth_side(y_, np.maximum(z_, .26)) - .010; yy = yc + R * np.cos(th); zz = ARCH_Z + R * np.sin(th)
    if hole is None: sheet(m, np.stack([np.column_stack([lerp(x0, xo(yy, zz), k), yy, zz]) for k in W(0, 1, 5)]), ('to', V(.56, yc, ARCH_Z)), 0, PU, 50)
    else:
        C = Func(lambda ab: np.stack([ab[:, 1], yc + R * np.cos(ab[:, 0] / R), ARCH_Z + R * np.sin(ab[:, 0] / R)], 1), 1); _, N = C(np.array([[R * 1.5, .6]])); C.sign = -1 if N[0][2] > 0 else 1; hx, hy, hr = hole
        a = math.acos((x0 - hx) / hr); t = W(-a, a, 22); q = np.stack([hx + hr * np.cos(t), hy + hr * np.sin(t)], 1); n_ = np.stack([R * np.arccos(np.clip((q[:, 1] - yc) / R, -1, 1)), q[:, 0]], 1); n_ = n_ if n_[0, 0] < n_[-1, 0] else n_[::-1]; u = th * R; lo, hi = W(u[0], n_[0, 0], 9), W(n_[-1, 0], u[-1], 9)
        loop = np.vstack([np.stack([u, xo(yy, zz)], 1), np.stack([hi[::-1], 0 * hi + x0], 1), n_[::-1][1:-1], np.stack([lo[::-1], 0 * lo + x0], 1)]); panel(m, C, loop, us=u[1:-1], vs=[.44, .49, .54, .59, .63], cell=.05, clear=.2, e=BUTT, mat=PU)
    return m
def side_wall(yc, R, z0, th, d=0):
    """Inner wall of a housing at x = WL, seen from the wheel: from z0 up to the shell."""
    m = MB(); t = th[(ARCH_Z + R * np.sin(th)) > z0 + .004]; yy, zz = yc + R * np.cos(t), ARCH_Z + R * np.sin(t); sheet(m, rows(np.column_stack([0 * t + WL + d, yy, 0 * t + z0]), np.column_stack([0 * t + WL + d, yy, lerp(z0, zz, .5)]), np.column_stack([0 * t + WL + d, yy, zz])), V(1, 0, 0), 0, PU); return m
def face_all(m, d):
    for q in m.p: face(q, d)
def housings():
    """Both wheel housings of the right side, and the plates that close the nose and the tail from below."""
    m = MB(); th = W(-.16, math.pi + .20, 34); m.join(arch_shell(YF, RA, th, (*TOW, TR))); m.join(side_wall(YF, RA, TF - .004, th)); th = W(-.20, math.pi + .16, 30); m.join(arch_shell(YR, RA_R, th)); m.join(side_wall(YR, RA_R, .400, th, .003)); bk = side_wall(YR, RA_R, .240, th, -.0015); face_all(bk, V(-1, 0, 0)); m.join(bk); rbox(m, (.4175, -1.000, .515), (.034, .050, .046), .005, 1, None, PU); rbox(m, (.4055, -1.000, .515), (.006, .080, .074), .003, 1, None, PU)      # stand for the upper end of the damper
    return m
def tuck(G, d=.012, c=(0, None, None)):
    """Pulls points that would come through the skin back toward the middle of the car until they are d inside."""
    P = A(G).reshape(-1, 3).copy(); z = P[:, 2].copy(); C = np.column_stack([P[:, 0] * .55, np.sign(P[:, 1]) * np.minimum(np.abs(P[:, 1]), 1.05), z]); lo, hi = np.zeros(len(P)), np.ones(len(P)); bad = body(P) > -d
    for _ in range(18): k = (lo + hi) / 2; ok = body(C + (P - C) * k[:, None]) < -d; lo = np.where(ok, k, lo); hi = np.where(ok, hi, k)
    P[bad] = (C + (P - C) * lo[:, None])[bad]; return P.reshape(np.shape(G))
def tuckz(G, d=.012):
    """Lowers points that would come through the top."""
    P = A(G).reshape(-1, 3).copy(); lo, hi = P[:, 2] - .09, P[:, 2].copy(); bad = body(P) > -d
    for _ in range(18): k = (lo + hi) / 2; ok = body(np.column_stack([P[:, :2], k])) < -d; lo = np.where(ok, k, lo); hi = np.where(ok, hi, k)
    P[bad, 2] = lo[bad]; return P.reshape(np.shape(G))
def split(m, sel):
    """Two meshes out of one: faces whose middle sel picks, and the rest."""
    a, b = MB(), MB()
    for q in m.p:
        k = sel(q['P'][q['F']].mean(1))
        for t, w in ((a, k), (b, ~k)):
            if w.any(): t.p.append(dict(q, F=q['F'][w], UV=q['UV'][w], N=None if q['N'] is None else q['N'][w]))
    return a, b
LOWER = lambda c: (c[:, 1] < -1.36) & (c[:, 2] < HZ0 + .034) & (np.abs(c[:, 0]) < LID_X - .020)      # what goes with the panel under the engine lid
def under(m, d=.004, zmin=.40, ymax=9):
    """The same for a finished mesh."""
    for q in m.p:
        P = A(q['P']); k = (P[:, 2] > zmin) & (P[:, 1] < ymax)
        if k.any(): P = P.copy(); P[k] = tuck(P[k], d); q['P'] = P
    return m
def door_in():
    """The shared inner door; the corner of its window frame stops at the waist instead of running down through the panel."""
    m = I.door_inner(); q = m.p[1]; P = A(q['P']).copy(); wl = DR.z(.8985); z0 = P[:, 2].copy(); P[:, 2] = np.maximum(z0, wl - .0015); P[:, 0] -= smooth_side(P[:, 1], z0) - smooth_side(P[:, 1], P[:, 2]); q['P'] = P; y = W(DR.y(.585), DR.y(-.480), 14); z = 0 * y + wl
    sheet(m, rows(np.stack([smooth_side(y, z) - .0245, y, z - .001], 1), np.stack([smooth_side(y, z) - .0205, y, z + .004], 1), np.stack([smooth_side(y, z) - .0165, y, z + .001], 1), np.stack([smooth_side(y, z) - .0165, y, z - .012], 1)), V(-.4, 0, 1), 0, 'rubber', 60); return m
def bellies():
    """Splash plate under the nose; the tail stays open for the engine except at its corners."""
    m = MB(); x = W(-.585, .585, 19); y0 = YF + RA * .985; yf = FRONT(x, .262) - .010; G = rows(*[np.column_stack([x, lerp(y0, yf, k), 0 * x + z]) for k, z in ((0, .318), (.10, .3165), (.55, .300), (.90, .272), (1, .258))]); sheet(m, tuck(G, .010), V(0, 0, -1), .0015, PU, 50)
    for s in (-1, 1): x = s * W(.395, .600, 6); y1 = YR - RA_R * .985; yr = REAR(x, .262) + .010; sheet(m, tuck(rows(*[np.column_stack([x, lerp(y1, yr, k), 0 * x + z]) for k, z in ((0, .330), (.5, .322), (.92, .286), (1, .268))]), .010), V(0, 0, -1), .0015, PU, 50)
    c = V(.33, -1.20, 0); ph = W(0, -math.pi / 2, 40); d = np.stack([np.cos(ph), np.sin(ph), 0 * ph], 1); G = []      # inner face of the rear corner, from the lower edge up to that plate
    for z, i in ((.2485, .006), (.262, .0085), (.290, .009), (.318, .009), (.334, .014)):
        lo, hi = 0 * ph, 0 * ph + .5
        for _ in range(26): q = (lo + hi) / 2; w = body(c + d * q[:, None] + V(0, 0, z)) < 0; lo, hi = np.where(w, q, lo), np.where(w, hi, q)
        G.append(c + d * (lo - i)[:, None] + V(0, 0, z))
    k = (G[0][:, 1] < YR - RA_R * .97) & (G[0][:, 0] > LID_X - .016); g = MB(); sheet(g, np.stack([q[k] for q in G]), ('to', V(.33, -1.20, .29)), 0, PU, 50); m.join(g); m.join(g.mirrored())
    return m
def tun(ax, y): return sstep((.105 - ax) / .042) * lerp(.108, .150, sstep((-y - .10) / .30))
def floor_z_(x, y):
    ax = np.abs(x); z = FL + 0 * x; z = z + .165 * sstep((y - .455) / .175) ** 1.0; rib = lambda t, w=.009, e=.008: 1 - sstep((np.abs(t) - w) / e)
    z = z + .026 * (1 - sstep((np.abs(y - .030) - .043) / .018)) * sstep((ax - .11) / .02) * sstep((.535 - ax) / .03)
    for c in (.185, .270, .355, .440, .515): z = z + .0060 * rib(ax - c) * (sstep((y - .110) / .03) * sstep((.43 - y) / .03) + sstep((y + .400) / .03) * sstep((-.085 - y) / .03))
    z = np.maximum(z, FL + tun(ax, y)); p = PAN - .010 * sstep((-.60 - y) / .3) + .032 * sstep((.165 - ax) / .055) * sstep((y + .93) / .02)
    for c in (.21, .29, .37): p = p - .0055 * rib(ax - c) * sstep((y + .915) / .03) * sstep((-.52 - y) / .03)
    return lerp(z, np.maximum(z, p), sstep((-.444 - y) / .040))
def floor():
    m, t = MB(), MB(); Y = np.unique(np.round(np.r_[FW, -.935, -.915, -.885, W(-.84, -.55, 8), -.52, -.495, W(-.487, -.440, 8), -.41, -.37, W(-.34, -.12, 6), -.085, -.055, -.031, -.013, .03, .073, .091, .110, .140, W(.19, .38, 5), .40, .43, W(.455, .630, 10)], 4))
    X = np.r_[0, .035, .062, .073, .084, .095, .107, .130, .150, *[c + d for c in (.185, .270, .355, .440, .515) for d in (-.017, -.009, .009, .017)], .548, .562]; X = np.unique(np.round(np.r_[-X, X], 4)); xx, yy = np.meshgrid(X, Y, indexing='ij'); k = np.where(yy < -.590, WL / .562, np.where(yy < -.545, lerp(1, WL / .562, sstep((-.545 - yy) / .045)), np.where(yy > .585, lerp(1, WL / .562, sstep((yy - .585) / .03)), 1))); xw = xx * k
    G = np.stack([xw, yy, floor_z_(xw, yy)], 2); sheet(m, G, V(0, 0, -1), 0, PU, 60); i = Y < -.415; sheet(t, G[:, i] + V(0, 0, .0016), V(0, 0, 1), 0, PB, 60); i = Y > .43; sheet(t, G[:, i] + V(0, 0, .0016), V(0, -.3, 1), 0, PB, 60)
    return m, t
def bulkhead():
    """Front bulkhead of the cabin, out to the skin on both sides, and the box under the windshield."""
    m = MB(); x = W(-1, 1, 25); zz = np.r_[W(.355, .60, 4), .72, .80]; G = []
    for z in zz: h = float(smooth_side(.605, z)) - .012; G.append(np.column_stack([x * h, 0 * x + .622, 0 * x + z]))
    sheet(m, tuckz(rows(*G), .024), V(0, -1, 0), 0, PB); h = W(-.555, .555, 25); sheet(m, tuckz(rows(np.column_stack([h, 0 * h + .622, 0 * h + .795]), np.column_stack([h, 0 * h + .628, 0 * h + .835]), *[np.column_stack([h, lerp(.628, WS(h, .872) - .006, k), 0 * h + lerp(.835, .858, k)]) for k in (.28, .52, .76)], np.column_stack([h, WS(h, .872) - .006, 0 * h + .858]), np.column_stack([h, WS(h, .880) - .020, 0 * h + .866])), .022), V(0, -1, .1), .0014, PB, 40)
    for s in (-1, 1):                                          # corner between floor, housing and sill
        z = W(.19, .60, 7); a = np.column_stack([0 * z + s * WL, 0 * z + .612, z]); b = np.column_stack([s * (smooth_side(.605, np.maximum(z, .25)) - .010), 0 * z + .606, z]); sheet(m, rows(a, (a + b) / 2, b), V(0, -1, 0), .0014, PB)
    return m
def shelf_y(z): return FW - .052 * np.clip((z - PAN) / (SHELF - PAN), 0, 1.1)            # rear bulkhead at height z
def rear_wall():
    """Rear bulkhead between bench and engine, shelf under the rear window, sides next to the bench."""
    m, u = MB(), MB(); fy = lambda z: FW - .052 * np.clip((z - PAN) / (SHELF - PAN), 0, 1.1); zz = [PAN - .042, PAN, .53, .548, .566, .62, .638, .656, .71, .728, .746, .80, SHELF - .014]; bead = {.548: .006, .638: .006, .728: .006}; x = np.r_[-WL, -.385, -.365, W(-.34, .34, 13), .365, .385, WL]; bl = sstep((WL - .022 - np.abs(x)) / .02); G = rows(*[np.column_stack([x, fy(z) - bead.get(z, 0) * bl, 0 * x + z]) for z in zz]); sheet(m, G, V(0, -1, 0), 0, PB, 34); sheet(m, G[[0, 1, 2, 5, 8, 12]] + V(0, .0016, 0), V(0, 1, 0), 0, PB)
    x = W(-.545, .545, 21); yb = RW(np.clip(np.abs(x), 0, .47), .880) + .012; f = fy(SHELF) + .115; sheet(m, tuck(rows(np.column_stack([x, 0 * x + f, 0 * x + SHELF - .012]), np.column_stack([x, 0 * x + f, 0 * x + SHELF]), np.column_stack([x, lerp(f, yb, .5), 0 * x + SHELF]), np.column_stack([x, yb, 0 * x + SHELF]), np.column_stack([x, yb - .004, 0 * x + SHELF + .008])), .010), V(0, 0, 1), .0014, PB, 40)
    for s in (-1, 1):
        y = W(FW - .010, -.592, 9); sheet(m, np.stack([np.column_stack([0 * y + s * (WL - d), y, 0 * y + z]) for d, z in ((.0016, PAN - .012), (.0016, .53), (.0016, .588), (.0012, .5945), (-.004, .5985), (-.012, .600))]), V(-s, 0, .3), 0, PB, 40); xo = lambda y, z: smooth_side(y, z) - .012; sheet(m, np.stack([np.column_stack([s * lerp(WL + .012, xo(y, .600), k), y, 0 * y + .600]) for k in (0, .5, 1)]), V(0, 0, 1), 0, PB)
        z = W(.588, SHELF - .010, 7); sheet(m, tuck(np.stack([np.column_stack([s * lerp(WL - .002, xo(-.96, z), k), fy(z) - .0005, z]) for k in (0, .33, .67, 1)]), .010), V(0, 1, 0), .0014, PB)                                                     # the bulkhead goes on over the housing out to the skin
        z = W(.20, .60, 6); sheet(m, np.stack([np.column_stack([lerp(s * WL, s * (smooth_side(YR + RA_R, np.maximum(z, .3)) - .012), k), 0 * z + YR + RA_R + .004, z]) for k in (0, .5, 1)]), V(0, 1, 0), 0, PB)          # in front of the housing
        y = W(-.592, -.415, 6); sheet(m, np.stack([np.column_stack([0 * y + s * .5635, y, 0 * y + z]) for z in (.190, .33, PAN + .001)]), V(s, 0, 0), .0014, PU); sheet(m, np.stack([np.column_stack([s * lerp(WL - .002, xo(y, PAN), k), y, 0 * y + PAN - .004]) for k in (0, .5, 1)]), V(0, 0, 1), .0014, PB)
    return m
def engine_bay():
    m, u, r = MB(), MB(), MB(); o = loop_ds(ccw(hatch_loop(.03)), .040); R = gutter_rows(HATCH, o, GUT); top = R[-1]; x, y, z = top.T; side = np.abs(o[:, 0]) > LID_X - .055; low = o[:, 1] < HZ0 + .012; high = o[:, 1] > .985
    q = top.copy(); f_ = side & ~low & ~high; q[f_, 0] = np.sign(x[f_]) * WL; q[f_, 2] -= .012; q[f_, 1] += .010 * (z[f_] < .74); q[high & ~f_, 1] += .001; q[high & ~f_, 2] -= .018; q[low & ~f_, 1] += .004; q[low & ~f_, 2] += -.004
    sheet(m, rows(*R, lerp(top, q, .5), q), ('from', V(0, -1.02, .45)), 0, PB, 40, cv=True); r.join(bulb(HATCH, o))
    # roof of the bay in front of the lid: back to the bulkhead
    h = W(-WL, WL, 13); yh = float(q[high, 1].mean()); zh = float(q[high, 2].mean()); sheet(m, rows(np.column_stack([h, 0 * h + yh - .006, 0 * h + zh]), np.column_stack([h, 0 * h + FW - .050, 0 * h + SHELF - .013])), V(0, 0, -1), .0014, PB)
    # side walls
    w = q[f_ & (x > 0)]; w = w[np.argsort(w[:, 1])]; w = w[np.argsort(np.arctan2(w[:, 2] - .62, -(w[:, 1] + 1.18)))] if False else w[np.argsort(o[f_ & (x > 0)][:, 1])]
    e_ = np.vstack([[(-1.452, LEDGE)], np.stack([w[:, 1], w[:, 2]], 1), [(FW - .048, SHELF - .014)], [(FW - .002, PAN)], [(FW, LEDGE)]]); P = resample(np.vstack([e_, e_[:1]]), .045)[:-1]; X_ = Func(lambda ab: np.stack([0 * ab[:, 0] + WL - .0055 * sum((1 - sstep((np.abs(ab[:, 0] - c) - .010) / .010)) * sstep((ab[:, 1] - .475) / .03) * sstep((.70 - ab[:, 1]) / .03) for c in (-1.02, -1.12, -1.22, -1.32)), ab[:, 0], ab[:, 1]], 1), 1); _, N = X_(np.array([[-1.17, .46]])); X_.sign = -1 if N[0][0] > 0 else 1
    g = MB(); panel(g, X_, P, us=np.sort(np.r_[[c + d for c in (-1.02, -1.12, -1.22, -1.32) for d in (-.020, -.010, .010, .020)], -1.39]), vs=[.475, .505, .55, .60, .65, .67, .70, .75, .80], cell=.045, clear=.25, e=BUTT, mat=PB)
    y = W(-1.452, FW, 13); s_ = MB(); sheet(s_, np.stack([np.column_stack([0 * y + a, y, 0 * y + b]) for a, b in ((WL, LEDGE + .010), (WL - .004, LEDGE + .002), (WL - .012, LEDGE), (.300, LEDGE), (.2965, LEDGE - .003), (.2965, LEDGE - .024))]), V(-.5, 0, 1), 0, PB, 50); g.join(s_); m.join(g); m.join(g.mirrored())
    k = MB(); y = W(-1.40, YR - RA_R - .0, 5); sheet(k, np.stack([np.column_stack([0 * y + WL + .003, y, 0 * y + b]) for b in (.345, .50, .62)]), V(1, 0, 0), 0, PU); sheet(k, np.stack([np.column_stack([0 * y + a, y, 0 * y + LEDGE - .0016]) for a in (.300, WL)]), V(0, 0, -1), 0, PU); u.join(k); u.join(k.mirrored())
    # tail crossmember under the lid, thin behind the pulley
    x = W(-.455, .455, 27); s = sstep((np.abs(x) - .150) / .070); yb = REAR(x, .44); zb = float(q[low, 2].mean()) + .001; pr = [(.024, .036, zb), (.022, .058, zb - .004), (.021, .066, zb - .012), (.021, .066, .362), (.019, .058, .352), (.012, .020, .350), (.010, .012, .342)]
    sheet(m, rows(*[np.column_stack([x, yb + lerp(a, b, s), 0 * x + z]) for a, b, z in pr]), V(0, 1, .2), .0014, PB, 40)
    M = rim(HATCH, (0, HZ0), (0, 1), .021, .030); latch_bed(m, M)
    for s in (-1, 1): lathe(r, [(.0095, 0), (.0095, .010), (.0075, .016), (0, .017)], 12, rim(HATCH, (s * .40, HZ0), (0, 1), .032, .036), 'rubber')
    return m, u, r
def frame_panel(ch, o, hs, d=.0150, us=None, vs=None):
    m = MB(); O = offset2(loop_ds(o, .045), .017); panel(m, Rev(ch, d), O, [(h, edge(gap=0, r=.005, fold=.0085)) for h in hs], us=us, vs=vs, cell=.05, e=edge(gap=0, r=.005, fold=.007), mat=PB); return m
def under_lid(ch, ab, d): K = on(ch, ab, -d); return xf(K[:3, 3], -K[:3, 2], K[:3, 0])
def pin(m, M):
    rbox(m, (0, 0, .001), (.056, .036, .003), .001, 1, M, 'steel_zinc'); lathe(m, [(.0055, .002), (.0055, .017), (.0078, .019), (.0078, .022), (.0045, .027), (0, .028)], 12, M, 'steel_zinc')
def hood_frame():
    """Pressed frame under the trunk lid."""
    o = ccw(hood_outline(.03)); R_ = lambda *p: rpoly([(a, b, .026) for a, b in p], .05); hs = []
    for s in (-1, 1): hs += [R_((s * .030, .745), (s * .235, .735), (s * .110, 1.02), (s * .030, 1.10)), R_((s * .285, .725), (s * .388, .715), (s * .372, 1.00), (s * .325, 1.175), (s * .150, 1.035)), R_((s * .030, 1.165), (s * .115, 1.085), (s * .285, 1.225), (s * .245, 1.305), (s * .030, 1.318))]
    m = frame_panel(HOOD, o, hs); pin(m, under_lid(HOOD, (0, 1.352), .0165))
    for s in (-1, 1): hinge_arm(m, HOOD, (s * .335, .715), 1)
    for x, y in ((0, .88), (0, 1.03), (-.258, .90), (.258, .90), (-.30, 1.24), (.30, 1.24)): lathe(m, PLUG, 10, under_lid(HOOD, (x, y), .0151), 'rubber', ang=30)
    return m
def hinge_arm(m, ch, ab, sg):
    """The half of a lid hinge that is screwed to the lid."""
    K = under_lid(ch, ab, .0170); rbox(m, (0, sg * .012 * (1 if K[1, 1] > 0 else -1), .002), (.030, .056, .0035), .001, 1, K, PB); [hexhead(m, K @ xf((0, (sg * .012 + k) * (1 if K[1, 1] > 0 else -1), .0035)), .010, .005, PB, False) for k in (-.015, .015)]
def lid_frame():
    """Pressed frame under the engine lid: open under the louvers."""
    o = ccw(hatch_loop(.03)); R_ = lambda *p: rpoly([(a, b, .024) for a, b in p], .05); hs = []
    for s in (-1, 1): hs += [R_((s * .030, .672), (s * .395, .672), (s * .385, .858), (s * .030, .858)), R_((s * .060, .455), (s * .400, .455), (s * .400, .622), (s * .060, .622)), R_((s * .030, .898), (s * .372, .898), (s * .345, .955), (s * .030, .955))]
    m = frame_panel(HATCH, o, hs); pin(m, under_lid(HATCH, (0, HZ0 + .021), .0165)); [hinge_arm(m, HATCH, (s * .30, .978), -1) for s in (-1, 1)]; return m
def lid_hinges():
    """The body's halves of both lids' hinges, and the strap that holds the engine lid."""
    m = MB()
    for (hx, hy, hz), x, d in ((HINGE_HOOD, .335, -1), (HINGE_ENGINE, .30, 1)):
        for s in (-1, 1): c = V(s * x, hy, hz - .026); lathe(m, [(.0045, -.017), (.0065, -.017), (.0065, .017), (.0045, .017)], 12, xf(c, (1, 0, 0)), PB); lathe(m, [(0, -.0185), (.0045, -.018), (.0045, .018), (0, .0185)], 10, xf(c, (1, 0, 0)), 'steel_zinc'); rbox(m, c + V(0, d * .010, -.010), (.030, .022, .004), .001, 1, None, PB)
    return m
def door_lip(m, z0):
    """Lip of the door seal above the waist: from the tube out to the frame of the door. Between the two one saw the skin from behind."""
    L = DGAP(); n = normals2(L); k = L[:, 1] > z0; i = int(np.argmax(k & ~np.roll(k, 1))); L, n, k = (np.roll(a, -i, 0) for a in (L, n, k)); L, n = L[k], n[k]; xs = smooth_side(L[:, 0], L[:, 1]); at = lambda e, d: np.column_stack([xs - d, L + n * e])
    for t in (1, -1): sheet(m, rows(at(.0215, .067), at(.0205, .052), at(.0232, .0335)), V(-t * .3, 0, -t), 0, 'rubber', 60)
    return m
def behind_card(m, ys, zs, d=.0780):
    """The inner face of the door is made of long flat pieces and stood through the door card where the side is round. Under the card it stays `d` inside the skin."""
    w = np.array([(a, b, 1 - a - b) for a in W(0, 1, 6) for b in W(0, 1, 6) if a + b < 1.001])
    for q in m.p:
        P = A(q['P']).copy(); F = A(q['F'], int); T = F if F.shape[1] == 3 else np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        for _ in range(12):
            S = np.einsum('kj,tjc->tkc', w, P[T]); over = smooth_side(S[..., 1], S[..., 2]) - S[..., 0] - d; ok = (S[..., 1] > ys[0]) & (S[..., 1] < ys[1]) & (S[..., 2] > zs[0]) & (S[..., 2] < zs[1]) & (over < .03); g = np.where(ok, over, 0).max(1)
            if g.max() < 1e-4: break
            push = np.zeros(len(P)); [np.maximum.at(push, T[:, j], g) for j in range(3)]; P[:, 0] += push * .8
        q['P'] = P
    return m
def build():
    o = {}; o['jamb'], o['jseal'] = I.jamb(); door_lip(o['jseal'], DR.z(.93)); o['door'] = behind_card(door_in(), (DR.y(-.480) + .010, DR.y(.605) - .010), (DR.z(.305) + .010, DR.z(.868) - .002)); o['latch_d'], o['latch_b'] = I.latch(); o['sill'] = I.sills(); o['hood'] = hood_frame(); o['lid'] = lid_frame(); o['trunk'], o['trunk_u'], o['trunk_s'] = trunk(); o['house'] = housings(); o['belly'] = bellies(); o['floor'], o['pan'] = floor(); o['bulk'] = bulkhead(); o['rear'] = rear_wall(); o['bay'], o['bay_u'], o['bay_s'] = engine_bay(); o['hinges'] = lid_hinges(); return o
