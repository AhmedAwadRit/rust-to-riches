"""Puts the Goshawk together: a coupe with a long hood, the six behind the front axle, a live axle, a trunk under the slope of the tail. The stages here replace those of the same name in build.py."""
import sys, fnmatch, bpy
import goshawk_numbers as sh_
from kit import *
from car import *
B = sys.modules['__main__']; cached = B.cached; f_ = V(-1, 1, 1); L = lambda m: m.mirrored()
import view
view.VIEWS.update({'front': ((0, 9, .62), (0, 0, .61), -2.4), 'rear': ((0, -9, .62), (0, 0, .61), -2.4), 'right': ((9, .11, .62), (0, .11, .62), -4.9), 'left': ((-9, .11, .62), (0, .11, .62), -4.9), 'top': ((0, .11, 9), (0, .111, 0), -4.9), 'under': ((0, .11, -9), (0, .111, 0), -4.9),
    'q_front': ((3.5, 5.0, 1.35), (0, .15, .54), 48), 'q_rear': ((3.4, -5.0, 1.65), (0, -.12, .54), 48), 'q_low': ((-2.6, 4.2, .42), (0, .4, .54), 42), 'eye': ((-.355, -.60, 1.024), (-.22, .5, .76), 17), 'bay': ((-.1, 2.6, 1.75), (0, 1.15, .5), 28), 'nose': ((.7, 3.5, .9), (.30, 2.1, .52), 45), 'tailc': ((1.1, -3.4, 1.05), (.35, -2.0, .60), 45), 'sidec': ((2.3, 1.1, 1.2), (.75, .3, .70), 40)})
def middle(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import goshawk_trim as T
    h = s.h; o = cached('trim', T.everything, 'common_trim', 'goshawk_skin', 'goshawk_trim')
    s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl']); s.add('aerial', o['aerial'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'light_indicator_fr', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r', 'light_indicator_rr'): c = middle(o[k]); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f_)
    s.add('glass_windshield', o['g']['windshield']); s.add('part_seal_windshield', o['s']['windshield']); s.add('glass_rear', o['g']['rear']); s.add('seal_rear_glass', o['s']['rear'])
    for S_, F_, k in (('r', lambda m: m, V(1, 1, 1)), ('l', L, f_)):
        D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_door_' + S_, F_(o['g']['door']), dh, D); s.add('seal_door_glass_' + S_, F_(o['s']['door']), dh, D); s.add('drip_rail_' + S_, F_(o['drip'])); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]); c = V(c[:, 0].max() - .012, c[:, 1].mean(), c[:, 2].max())
        s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_); s.add('badge_side_' + S_, o['signs']['side_' + S_]); s.add('glass_quarter_' + S_, F_(o['g']['quarter'])); s.add('seal_quarter_' + S_, F_(o['s']['quarter'])); s.add('trim_side_' + S_, F_(o['side']))
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    for e, (m, fr, M) in zip('fr', o['plates']): s.add('plate_' + e, m, None, None, M); s.add('plate_frame_' + e, fr)
    s.add('badge_front', o['signs']['front']); s.add('badge_rear', o['signs']['rear']); s.add('trim_hood', o['hood'], h['hood'], 'hinge_hood'); s.add('trim_lid', o['lid'], h['hatch'], 'hinge_trunk')
def cabin(s, opt):
    import goshawk_dash as D
    o = cached('cabin', D.build, 'goshawk_dash', 'goshawk_trim', 'common_cabin', 'common_trunk', 'common_inner'); h = s.h; r_ = s.rm; two = lambda k: MB().join(o[k]).join(L(o[k])); I = lambda m: m
    r_.add('carpet', o['carpet'], way='warp'); r_.add('mats', o['mats'], way='warp'); s.add('dashboard', o['dash']); s.add('hinge_glovebox', *o['glove']); s.add('radio', o['radio'], D.RADIO); m, lamps, gl = o['cl']; s.add('cluster', m, D.CL); s.add('glass_gauges', gl, D.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, small, p, a in D.NEEDLES: R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = D.CLM @ xf(p) @ R; s.add(n, o['ns' if small else 'nl'].moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    s.add('part_steering_wheel', o['wheel'], None, None, D.WM_); m, st, b, k = o['col']; s.add('steering_column', m, D.WC - D.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', o['key'], None, 'ignition_barrel', k); ped, br = o['ped']; box = V(-.392, .742, .565); r_.add('pedal_box', br, way='move', near=box)
    for n, (q, p) in ped.items(): r_.add(n, q, p, way='move', near=box)
    g, gp, bz, hb, hp, b2 = o['lev']; s.add('gear_lever', g, gp); s.add('handbrake', hb, hp); s.add('console', MB().join(o['con']).join(bz).join(b2))
    for k, F, q in (('r', I, 1), ('l', L, -1)): T = np.eye(4); T[0, 3] = q * D.SEAT[0]; s.add('part_seat_' + k, F(o['seat']).moved(T), (q * D.SEAT[0], D.SEAT[1], .22))
    s.add('belts', two('belt')); m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); r_.add('part_heater_core', o['heat'], (.02, .690, .560), way='move'); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, RF.y(-.12), RF.z(1.365))); s.add('trim_pillars', two('pil')); s.add('trim_quarter', two('quarter')); s.add('trim_sills', two('sill')); s.add('parcel_shelf', o['shelf']); s.add('trim_rear_window', o['frame']); s.add('cabin_ledge', o['ledge']); r_.add('trunk_board', o['board'], (0, -1.02, .426), way='warp')
    m, lv, H_, wd, W_, kn, P = o['card']
    for S_, F in (('r', I), ('l', L)): k = f_ if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D_ = 'hinge_door_' + S_; s.add('door_card_' + S_, F(m), dh, D_); s.add('door_pull_' + S_, F(lv), H_[:3, 3] * k, D_); s.add('winder_' + S_, F(wd), W_[:3, 3] * k, D_); s.add('lock_knob_' + S_, F(kn), P * k, D_)
    if 'rim' in s.me: s.inst('part_wheel_spare', s.me['rim'], D.SPARE); s.add('tire_spare', s.spare.moved(D.SPARE), None, 'part_wheel_spare', D.SPARE); s.add('spare_clamp', D.clamp())
def valance(m):
    """Behind the rear bumper: from the folded lower edge of the skin up to the floor."""
    from goshawk_shape import ZE
    x = np.linspace(-.640, .640, 21); z1 = RM.z(.352); sheet(m, rows(*[np.stack([x, REAR(x, z) + d, 0 * x + z], 1) for d, z in ((.0060, ZE + .0050), (.0120, ZE + .0005), (.0220, ZE + .0040), (.0300, lerp(ZE, z1, .5)), (.0360, z1 + .0010))]), V(0, .3, -1), 0, 'paint_under', 40)
def rim():
    """The shared cast wheel with eight slots, with fewer rings where the tire or the brake hides them: four wheels are a tenth of the car."""
    from common_wheels import wm
    mat = 'alloy_cast'; n = 8; m = MB(); o = [(.1375, .0165), (.1560, .0390), (.1660, .0585), (.1738, .0628), (.1700, .0640), (.1595, .0590), (.1548, .0520), (.1520, .0365), (.1375, .0265), (.1375, -.004), (.1485, -.015), (.1502, -.050), (.1715, -.0637), (.1690, -.0575), (.1560, -.012)]
    g = MB(); lathe(g, o, 40, wm((0, 0, 0)), mat, closed=True, ang=40); q = g.p[0]; f = q['P'][q['F']]; c = f.mean(1); nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); i = np.argmax(c[:, 0])
    if nn[i][0] < 0: g.flip()
    m.join(g); h = Spline([(.028, .0405), (.060, .0405), (.0655, .0425), (.0720, .0490), (.0800, .0520), (.0950, .0535), (.1100, .0520), (.1240, .0465), (.1330, .0395), (.1380, .0310)]); Rm = .10; L_ = 2 * np.pi * Rm; W = np.linspace
    for s, off in ((1, 0), (-1, -.0110)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off * sstep((ab[:, 1] - .064) / .010) - .0036 * (off < 0), ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .05]])); ch.sign = s if N[0][0] > 0 else -s
        u = W(0, L_, 41); vs = [.045, .060, .0665, .073, .080, .0945, .114, .1255, .1320] if s > 0 else [.066, .078, .131]; sm = np.r_[.0290, vs, .1380]; hs = []
        outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([0 * sm + L_, sm], 1), BUTT), (np.stack([u[::-1], u * 0 + .1380], 1), BUTT), (np.stack([0 * sm, sm[::-1]], 1), BUTT)]
        for i in range(n):
            a = (i + .5) * L_ / n; w = lambda r: .0072 * r / .10 + .0006; P = [(a + (r - .103) * .16 + sg * w(r) * Rm / r, r) for r, sg in ((.0850, -1), (.0850, 1), (.1240, 1), (.1240, -1))]; hs.append((rpoly([(*p, .0040) for p in P], .02, arc=3), edge(gap=0, r=.0022, fold=.0095 if s > 0 else 0, seg=2 if s > 0 else 0)))
        g = MB(); panel(g, ch, outer, hs, us=u[1:-1] if s > 0 else u[2:-1:4], vs=vs, cell=.012, mat=mat, clear=.2); m.join(g)
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 12, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), mat, ang=20)
    a = -1.15; tube(m, [(.040, .140 * np.cos(a), .140 * np.sin(a)), (.052, .137 * np.cos(a), .137 * np.sin(a)), (.070, .134 * np.cos(a), .134 * np.sin(a))], [.0052, .0042, .0034], 7, 'rubber'); return m
def chassis(s, opt):
    """The shared one with the i6. The tail pipe ends under the bumper, not behind it."""
    import common_wheels as C
    c, C.rim_cast, B.cached = B.cached, rim, lambda n, fn, *m: c_(n + '_rim', fn, *m); c_ = c
    try: B.chassis(s, opt)
    finally: B.cached = c
    y0 = -1.950; o = s.o['part_exhaust_rear']; dy = s.world['part_exhaust_rear'][1, 3]; e = min(v.co.y for v in o.data.vertices) + dy; k = (-2.062 - y0) / (e - y0)
    for v in o.data.vertices:
        if v.co.y + dy < y0: v.co.y = y0 + (v.co.y + dy - y0) * k - dy
    t = s.o['mount_exhaust_tip']; M = s.world['mount_exhaust_tip']; d = y0 + (M[1, 3] - y0) * k - M[1, 3]; M[1, 3] += d; t.location.y += d
def inner(s, opt):
    """The shared inside of the body with a flat trunk floor, and a hump over the front end of the axle, where the propeller shaft comes closest."""
    import common_inner as I
    w, c, vl = I.WELL, B.cached, I.valance; I.WELL = V(0, -9); I.valance = valance; B.cached = lambda n, fn, *m: c(n + '_own2', fn, *m, 'goshawk_trim')
    import goshawk_trim as T; hi, fw = I.hood_inner, I.firewall; I.hood_inner = lambda: hi().join(T.hood_leaf())
    def wall():
        """The shared bulkhead and the strip from its upper edge to the cowl."""
        m = fw(); from goshawk_shape import H, HOOD_BACK
        for q in m.p: P = q['P']; k = (np.abs(P[:, 1] - sh_.FIT['fire']) < .02) & (np.abs(P[:, 0]) > .60); P[k, 2] = np.minimum(P[k, 2], H(P[k, 0], P[k, 1]) - .046)          # its upper corners stood in the frame of the hood
        x = np.linspace(-.690, .690, 25); y1 = sh_.FIT['fire'] + .0045; yb = HOOD_BACK(x) - .0085; zt = H(x, yb) - .0170
        sheet(m, rows(*[np.stack([x, y, z], 1) for y, z in ((0 * x + y1, 0 * x + .735), (0 * x + y1, 0 * x + .800), (lerp(y1, yb, .5), zt - .014), (yb, zt))]), V(0, 1, 0), 0, 'paint_body', 40); return m
    I.firewall = wall; add = s.add; jb = I.jamb
    def jamb(*a, **k): m, r = jb(*a, **k); T.door_lip(r); return m, r
    di = I.door_inner; I.jamb = jamb; I.door_inner = lambda *a, **k: T.behind_card(di(*a, **k), (-.640, .200), (.322, .778))
    def clean(name, m, *a, **k):
        if name in ('body_floor', 'body_trunk'):          # the well that is not there leaves triangles without area at the rear edge
            for q in m.p:
                x = q['P'][q['F']]; ok = np.linalg.norm(np.cross(x[:, 2] - x[:, 0], x[:, -1] - x[:, 1] if x.shape[1] == 4 else x[:, 1] - x[:, 0]), axis=1) > 1e-8; q['F'], q['UV'] = q['F'][ok], q['UV'][ok]; q['N'] = None if q['N'] is None else q['N'][ok]
            m.p = [q for q in m.p if len(q['F'])]
        return add(name, m, *a, **k)
    s.add = clean
    try: B.inner(s, opt)
    finally: del s.add; I.WELL, B.cached, I.valance, I.hood_inner, I.firewall, I.jamb, I.door_inner = w, c, vl, hi, fw, jb, di
    from goshawk_shape import body
    bpy.context.view_layer.update()
    for n in ('trunk_inner', 'hood_inner'):          # the frames under the lids stay 6 mm below the skin: on the tight bends its flat facets cut the corner, and a frame right under it would show as a line
        o = s.o[n]; T_ = A(o.matrix_world.translation[:]); P = A([v.co[:] for v in o.data.vertices], float) + T_
        for _ in range(4):
            f = body(P) + .006; k = f > 0; g = np.stack([(body(P + V(*d)) - body(P - V(*d))) / .002 for d in ((.001, 0, 0), (0, .001, 0), (0, 0, .001))], 1); P[k] -= (g / np.maximum((g ** 2).sum(1), .2)[:, None] * f[:, None])[k]
        for v, p in zip(o.data.vertices, P - T_): v.co = p
    for n in ('body_floor', 'body_trunk'):          # the tail tucks in at its lower corners, the shared floor ends in a straight line: bring it 5 mm inside the skin
        vs = [v for v in s.o[n].data.vertices if v.co.y < -1.64 and v.co.z < .46]; P = A([v.co[:] for v in vs], float)
        for _ in range(6):
            f = body(P) + .0050; k = f > 0; g = np.stack([(body(P + V(*d)) - body(P - V(*d))) / .002 for d in ((.001, 0, 0), (0, .001, 0))], 1); P[k, :2] -= (g / np.maximum((g ** 2).sum(1), .2)[:, None] * f[:, None])[k]
        for v, p in zip(vs, P): v.co = p
        for v in s.o[n].data.vertices:
            x, y, z = v.co
            if .33 < z < .415 and abs(x) < .12 and -1.14 < y < -.84: v.co.z = z + .022 * float((1 - sstep((abs(x) - .045) / .05)) * sstep((y + 1.13) / .05) * (1 - sstep((y + .90) / .05)))
# Every material of a part is a draw call of its own, once more for each lamp that throws shadows. Small pieces take the material of a neighbor that looks the same.
FEW = (('cap_* badge* grille part_steering_wheel', 'enamel_white>chrome'), ('cap_*', 'plastic_black>enamel_black'), ('grille', 'enamel_black>plastic_black black_void>plastic_black chrome_dull>chrome'), ('handbrake', 'chrome_dull>chrome'), ('part_steering_wheel', 'plastic_dash>enamel_black'),
       ('console', 'black_void>plastic_dash_dark steel_black>plastic_dash_dark carpet>plastic_dash_dark'), ('dashboard', 'black_void>plastic_dash_dark plastic_dash>plastic_dash_dark'), ('hinge_glovebox', 'black_void>vinyl'), ('radio plate_frame_*', 'steel_black>plastic_black'), ('steering_column', 'steel_black>plastic_dash steel_bare>chrome'),
       ('part_seat_*', 'steel_zinc>steel_black'), ('door_card_*', 'fabric_seat>vinyl'), ('door_latch_*', 'steel_bare>steel_zinc black_void>steel_black'), ('body_strikers part_tie_rod_* part_axle_rear part_propshaft', 'steel_bare>steel_zinc'), ('body_front', 'black_void>steel_black'), ('part_axle_rear', 'brake_line>steel_zinc'),
       ('body_lines', 'brass>brake_line plastic_black>rubber'), ('part_brake_servo', 'brass>alloy_cast plastic_black>steel_black'), ('lamp_front_* lamp_rear_* light_head_*', 'steel_zinc>reflector'), ('part_exhaust_*', 'steel_zinc>exhaust_steel'), ('part_rack', 'steel_black>rubber'), ('part_radiator', 'rubber>plastic_black'),
       ('part_loom', 'copper>rubber plastic_black>rubber'), ('part_shock_*', 'chrome>steel_zinc'), ('part_strut_*', 'chrome>steel_black'), ('part_caliper_*', 'steel_zinc>cast_iron'), ('part_arm_*', 'cast_iron>steel_black steel_zinc>steel_black'), ('part_panhard part_antiroll', 'steel_zinc>steel_black'))
def fewer(s):
    n = 0; done = set()
    for name, o in s.o.items():
        if o.type != 'MESH' or o.data.name in done: continue
        done.add(o.data.name); me = o.data
        for pat, rules in FEW:
            if not any(fnmatch.fnmatch(name, p) for p in pat.split()): continue
            for r in rules.split():
                a, b = r.split('>'); names = [m.name for m in me.materials]
                if a not in names or b not in names: continue
                i, j = names.index(a), names.index(b)
                for p in me.polygons:
                    if p.material_index == i: p.material_index = j
                want = {names[p.material_index] for p in me.polygons}; me.materials.pop(index=i); n += 1; assert {me.materials[p.material_index].name for p in me.polygons} == want, name
    print('surfaces saved:', n)
def finish(s, opt):
    import goshawk_finish as N; N.finish(s, B.screw); fewer(s)
STAGES = dict(trim=trim, chassis=chassis, inner=inner, cabin=cabin, finish=finish)
