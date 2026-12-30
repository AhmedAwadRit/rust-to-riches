"""What only the Loaf has: a sliding door on the right with its rail, seats on boxes, a bare load bay, the battery over the gearbox."""
import __main__ as B
import bpy
from kit import *
import car as sh
own = sh.own; f_ = V(-1, 1, 1); L = lambda m: m.mirrored()
def drop(s, *names):
    for n in names: o = s.o.pop(n); s.world.pop(n); bpy.data.objects.remove(o)
def fresh(stage, s, opt):
    """A shared stage with pieces of this car in it: its store must also notice changes in this file."""
    c = B.cached; B.cached = lambda n, fn, *m: c(n, fn, *m, 'loaf_stages')
    try: stage(s, opt)
    finally: B.cached = c
def tuck(m, d, top=9.):
    """Pulls every point back until it lies d under the skin. For pieces that were drawn for a squarer car."""
    e = 1e-4
    for q in m.p:
        P = q['P'].copy()
        for _ in range(6):
            k = sh.body(P) + d; i = (k > 0) & (P[:, 2] < top)
            if not i.any(): break
            Q = P[i]; g = np.stack([sh.body(Q + V(*(e * (j == a) for j in range(3)))) - sh.body(Q - V(*(e * (j == a) for j in range(3)))) for a in range(3)], 1) / (2 * e); P[i] = Q - g * (k[i] / np.maximum((g ** 2).sum(1), .2))[:, None]
        if not np.array_equal(P, q['P']): q['P'] = P; q['N'] = None
    return m
def clear(m, d):
    """Moves a stiff piece down and back until all of it lies d under the skin."""
    v = V(0, 0, 0)
    for _ in range(12):
        k = max(sh.body(q['P'] + v).max() for q in m.p) + d
        if k <= 0: break
        v = v + V(0, -.5, -.85) * k
    for q in m.p: q['P'] = q['P'] + v
    return m
def skin(s, opt):
    B.skin(s, opt); d = B.cached('skins', None, 'common_skin', sh.NAME + '_skin'); P, _ = sh.SIDE(np.array([[sh.FLAP[0], sh.FLAP[1] + .055]])); drop(s, 'hinge_fuel')
    s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0)); s.add('body_side_slide', d['slide'], SLIDE)
SLIDE = V(.70, -.82, .85)
def trim(s, opt):
    B.trim(s, opt); h, r = own('trim').slide_fittings(); s.add('slide_handle_r', h, SLIDE, 'body_side_slide'); s.add('slide_rail_r', r)
def cap():
    """Wheel cap with the K of the maker."""
    from common_wheels import wm, fixout
    m = MB(); lathe(m, [(.0305, .0405), (.0310, .0440), (.0285, .0500), (.0225, .0528), (.0212, .0522), (0, .0522)], 28, wm((0, 0, 0)), 'plastic_black', ang=30); fixout(m, V(1, 0, 0)); M = xf((.0521, 0, 0), (1, 0, 0), (0, 1, 0))
    for o in ([(-.0105, -.0105), (-.0060, -.0105), (-.0060, .0105), (-.0105, .0105)], [(-.0035, 0), (.0055, -.0105), (.0115, -.0105), (.0025, 0), (.0115, .0105), (.0055, .0105)]): plate(m, A(o), .0012, (), M, .0003, 'steel_wheel', False)
    return m
def chassis(s, opt):
    import common_fwd as C
    C.wheelcap = cap; fresh(B.chassis, s, opt)
def inner(s, opt):
    """The shared one without the low side panels of the trunk and with the end of the sill cut off at the load floor: here a bare wall stands there."""
    import common_inner as I
    full, sills, front, side, arch = I.rear_body, I.sills, I.bay_front, I.bay_side, I.rear_arch
    def rear_body(): m, q = full(); m.p = [p for p in m.p if not (len(p['P']) in (12, 15, 24) and p['mat'] == 'paint_body' and np.abs(p['P'][:, 0]).min() > .40)]; return m, q
    def low_sills():
        m = sills()
        for p in m.p:
            if np.ptp(p['P'][:, 1]) < .004 and p['P'][:, 1].max() < -.5: p['P'] = np.minimum(p['P'], [9, 9, .425])
        return m
    I.rear_body, I.sills, I.bay_front, I.bay_side, I.rear_arch = rear_body, low_sills, lambda: tuck(front(), .006), lambda: tuck(side(), .005), lambda: tuck(arch(), .010, .32); fresh(B.inner, s, opt); I.rear_body, I.sills, I.bay_front, I.bay_side, I.rear_arch = full, sills, front, side, arch
def bay(s, opt):
    B.bay(s, opt); T = 'steel_black'; c = V(*sh.PLACE['part_battery']); m = MB(); x0, x1 = -sh.UN.x(.497) + .001, c[0] - .115; z = c[2] - .006
    # console the battery stands on, welded to the wing
    for y in (c[1] - .075, c[1] + .075): plate(m, rpoly([(x0, z - .110, .004), (x0 + .014, z - .110, .01), (c[0] + .100, z - .022, .01), (c[0] + .100, z, .003), (x0, z, .003)], .05), .003, [rpoly([(x0 + .020, z - .070, .01), (c[0] + .020, z - .026, .008), (x0 + .020, z - .026, .01)], .03)], np.array([[1, 0, 0, 0], [0, 0, 1, y - .0015], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0006, T, True)
    rbox(m, (x0 + .003, c[1], z - .055), (.004, .200, .116), .001, 1, None, T); [hexhead(m, xf((x0 + .005, c[1] + u, z - .055 + v), (1, 0, 0)), .012, .006, 'steel_zinc', True) for u in (-.045, .045) for v in (-.025, .025)]; s.add('battery_console', m)
def cabin(s, opt):
    """As the shared stage, with the Loaf's own pieces. Names of what the game turns or hides are the same."""
    K = own('dash')
    def make():
        o = {k: getattr(K, k)() for k in ('carpet', 'dash', 'stack', 'cluster', 'glovebox', 'wheel', 'column', 'pedals', 'levers', 'seat', 'seat_box', 'belts', 'lining', 'pillars', 'sill_trim', 'card', 'load_floor', 'bay_edges', 'fuel_cover', 'bulkhead')}; o['nl'] = K.needle(.036); o['ns'] = K.needle(.019, .0020, .005); w, F_ = K.bay_wall(); o['wall'] = w; o['boards'] = K.boards(); o['slide'] = K.slide_inside(F_); return o
    o = B.cached('cabin', make, 'common_cabin', 'common_inner', 'loaf_dash', 'loaf_trim'); r_ = s.rm; h = s.h; two = lambda k: MB().join(o[k]).join(L(o[k]))
    r_.add('carpet', o['carpet'], way='warp'); s.add('dashboard', MB().join(o['dash']).join(o['stack'][0])); s.add('hinge_glovebox', *o['glovebox']); s.add('radio', o['stack'][1], K.RADIO); m, lamps, gl = o['cluster']; s.add('cluster', m, K.CL); s.add('glass_gauges', gl, K.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, small, p, a in K.NEEDLES: M = K.CLM @ xf(p); R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = M @ R; Q = M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); s.add(n, o['ns' if small else 'nl'].moved(M), None, 'cluster', Q)
    s.add('part_steering_wheel', o['wheel'], None, None, K.WM_); m, st, b, k = o['column']; s.add('steering_column', m, K.WC - K.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', K.key(k), None, 'ignition_barrel', k); ped, br = o['pedals']; box = V(-.392, .742, .565); T = np.eye(4); T[0, 3] = .030; mv = lambda q: q.moved(T); r_.add('pedal_box', mv(br), way='move', near=box)          # 3 cm nearer to the middle than in the Pico: the cab is narrower
    for n, (q, p) in ped.items(): r_.add(n, mv(q), A(p) + V(.030, 0, 0), way='move', near=box)
    g, gp, bz, hb, hp, b2 = o['levers']; s.add('gear_lever', g, gp); s.add('handbrake', hb, hp); s.add('console', MB().join(bz).join(b2))
    P0 = V(.34, -.215, .270)
    for k, sg in (('r', 1), ('l', -1)): v = V(sg, 1, 1); s.add('part_seat_' + k, o['seat'] if sg > 0 else L(o['seat']), K.SEAT * v)
    s.add('seat_boxes', two('seat_box')); s.add('belts', two('belts')); m, v, r, g, l = o['lining']; tuck(m, .022); clear(v, .026); s.add('headliner', MB().join(m)); s.add('visors', v); r_.add('part_heater_core', K.heater_core(), (.02, .690, .560), way='move'); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, sh.RF.y(-.12), sh.RF.z(1.365))); s.add('trim_pillars', tuck(two('pillars'), .014)); s.add('trim_sills', two('sill_trim'))
    fl, lid, riser = o['load_floor']; s.add('body_bay', MB().join(two('wall')).join(fl).join(riser)); s.add('trunk_board', lid, (-.117, -1.38, .436)); s.add('trim_bay', two('boards').join(two('bay_edges')).join(o['slide']).join(o['fuel_cover'])); s.add('bulkhead', o['bulkhead'])
    m, lv, H_, wd, W_, kn, P = o['card']
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = f_ if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D = 'hinge_door_' + S_; s.add('door_card_' + S_, F_(m), dh, D); s.add('door_pull_' + S_, F_(lv), H_[:3, 3] * k, D); s.add('winder_' + S_, F_(wd), W_[:3, 3] * k, D); s.add('lock_knob_' + S_, F_(kn), P * k, D)
    from common_inner import WELL
    M = xf(V(*WELL, sh.RM.z(.322)), (0, 0, 1)) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]])
    if 'rim' in s.me: s.inst('part_wheel_spare', s.me['rim'], M); s.add('tire_spare', s.spare.moved(M), None, 'part_wheel_spare', M)
def finish(s, opt):
    """Seat bolts stand on the boxes, at the ends of the narrower runners."""
    import common_finish as C
    K = own('dash')
    def screw(s_, fid, af, d, l, p, n, parent=None, nut=False):
        if fid.startswith('seat_'): i = int(fid[-1]) - 1; sg = -1 if fid[5] == 'l' else 1; p = K.SEAT + V(((-1, 1, 1, -1)[i]) * .180, (-.235, -.235, .190, .190)[i], .0145); p = p * V(sg, 1, 1)
        B.screw(s_, fid, af, d, l, p, n, parent, nut)
    C.finish(s, screw)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
