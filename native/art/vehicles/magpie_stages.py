"""What only the Magpie has: an open tub, a windshield that stands free, a top that is folded or raised."""
import __main__ as B
import bpy
from kit import *
import car as sh
from common_shape import on
own = sh.own; f_ = V(-1, 1, 1); L = lambda m: m.mirrored()
def drop(s, *names):
    for n in names: o = s.o.pop(n); s.world.pop(n); bpy.data.objects.remove(o)
def fresh(stage, s, opt):
    """A shared stage with pieces of this car in it: its store must also notice changes in these files."""
    c = B.cached; B.cached = lambda n, fn, *m: c(n, fn, *m, 'magpie_stages', 'magpie_inner', 'magpie_shape')
    try: stage(s, opt)
    finally: B.cached = c
def skin(s, opt):
    d = B.cached('skins', own('skin').skins, 'common_skin', 'magpie_skin'); h = B.hinge_points(); s.h = h
    s.add('body_side_r', d['side_r']); s.add('body_side_l', d['side_l'].mirrored()); s.add('body_ends', MB().join(d['nose']).join(d['tail'])); s.add('fender_r', d['fender']); s.add('fender_l', d['fender'].mirrored())
    s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_trunk', d['trunk'], h['hatch']); s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', d['door'].mirrored(), h['door'] * f_)
    P, _ = sh.SIDE(np.array([[sh.FUEL[0] + .040, sh.FUEL[1]]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def tops(s, opt):
    import magpie_top as K
    def make(): o = {}; o['scr'] = K.screen(); o['side'] = K.side_glass(); o['up'] = K.raised(); o['down'] = K.folded(); return o
    o = B.cached('tops', make, 'magpie_top', 'magpie_shape'); g, r, f = o['scr']; s.add('glass_windshield', g); s.add('part_seal_windshield', r); s.add('frame_windshield', f)
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = s.h['door'] * (f_ if S_ == 'l' else 1); D = 'hinge_door_' + S_; g, v, f, r = o['side']; s.add('glass_door_' + S_, F_(g), dh, D); s.add('glass_vent_' + S_, F_(v), dh, D); s.add('trim_vent_' + S_, F_(f), dh, D); s.add('seal_door_glass_' + S_, F_(r), dh, D)
    c, g, k = o['up']; s.add('top_up', c); s.add('top_up_frame', k, (0, 0, 0), 'top_up'); s.add('glass_top', g, (0, 0, 0), 'top_up'); s.add('top_down', o['down'])
def mid(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import magpie_trim as T; h = s.h
    def make():
        o = dict(front=T.blade(True), rear=T.blade(False), lf=T.lamps_front(), lr=T.lamps_rear(), grille=T.grille(), side=T.side_trim(), handle=T.handle(), mirror=T.mirror(), cowl=T.cowl(), wipers=T.wipers(), plates=T.plates(), aerial=T.aerial(), hood=T.hood_trim(), lid=T.lid_trim(), filler=T.filler()); return o
    o = B.cached('trim', make, 'common_trim', 'magpie_trim'); tops(s, opt); s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl'])
    for k, m in {**o['lf'], **o['lr']}.items(): c = mid(m); l = {'light_indicator_fr': 'light_indicator_fl', 'light_indicator_rr': 'light_indicator_rl'}.get(k, k[:-1] + 'l'); s.add(k, m, c); s.add(l, L(m), c * f_)
    a, b, c = o['side']; m, f = o['handle']; mi, gl, at = o['mirror']
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = 1 if S_ == 'r' else f_; D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('trim_side_' + S_, MB().join(F_(a)).join(F_(c))); s.add('trim_door_' + S_, F_(b), dh, D); s.add('handle_' + S_, F_(m), dh, D); s.add('handle_flap_' + S_, F_(f), mid(f) * k, D); s.add('mirror_' + S_, F_(mi), at * k, D); s.add('mirror_glass_' + S_, F_(gl), at * k, 'mirror_' + S_)
    for n, (m, b, nn) in zip(('wiper_l', 'wiper_r'), o['wipers']): s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    pf, ff, Mf, pr, fr, Mr, lamp = o['plates']; s.add('plate_frame_f', ff); s.add('plate_f', pf, None, None, Mf); s.add('plate_frame_r', fr.join(lamp)); s.add('plate_r', pr, None, None, Mr); s.add('aerial', o['aerial']); s.add('trim_hood', o['hood'], h['hood'], 'hinge_hood'); s.add('trim_trunk', o['lid'], h['hatch'], 'hinge_trunk'); s.add('trim_fuel', o['filler'], tuple(s.world['hinge_fuel'][:3, 3]) if hasattr(s.world['hinge_fuel'], 'shape') and s.world['hinge_fuel'].shape == (4, 4) else (0, 0, 0), 'hinge_fuel'); T.badges(s, h)
def cap():
    """Small domed hub cap, bright, with the badge of the make."""
    from common_wheels import wm, fixout
    m = MB(); lathe(m, [(.0320, .0400), (.0330, .0440), (.0315, .0510), (.0265, .0570), (.0215, .0590), (.0205, .0585), (0, .0585)], 32, wm((0, 0, 0)), 'chrome', ang=40); fixout(m, V(1, 0, 0)); return m.join(own('trim').badge(xf((.0578, 0, 0), (1, 0, 0), (0, 1, 0)), .62))
BASE = dict(B.STAGES)          # the shared stages, before build.py puts the ones below in their place
def chassis(s, opt):
    import common_rwd as C
    a, u = C.cap_own, C.UN; C.cap_own = cap; C.UN = Tower(u)
    C.XP = -.063                                             # the exhaust lies closer to the shaft: at the shared place (-.087) the silencer came through the side of this narrow tunnel into the cabin
    try: fresh(BASE['chassis'], s, opt)
    finally: C.cap_own, C.UN = a, u
class Tower:
    """The lines of the engine bay, with the top of the front struts where this car has it."""
    def __init__(self, un): self.un = un
    def __getattr__(self, k): return getattr(self.un, k)
    def v(self, x, y, z): return V(sh.TOWER[0], self.un.y(y), sh.TOWER[1]) if (x, z) == (.535, .752) else self.un.v(x, y, z)
class Shared:
    """common_inner as the Magpie's own pieces see it: the shared pieces under their names, though the stage already holds the Magpie's."""
    def __init__(self, mod, old): self.__dict__.update(mod=mod, old=old)
    def __getattr__(self, k): return self.old[k] if k in self.old else getattr(self.mod, k)
    def __setattr__(self, k, v): setattr(self.mod, k, v)
def inner(s, opt):
    import common_inner as I, common_trunk as K, magpie_inner as M
    mine = [(I, k) for k in ('jamb', 'door_inner', 'bay_side', 'bay_front', 'rear_arch', 'firewall', 'floor')] + [(K, k) for k in ('trunk_body', 'lid_inner')]; old = [getattr(m, k) for m, k in mine]; M.I = Shared(I, {k: v for (m, k), v in zip(mine, old) if m is I}); c = B.cached
    for m, k in mine: setattr(m, k, getattr(M, k))
    B.cached = lambda n, fn, *mods: c(n, fn, *mods, 'magpie_inner', 'magpie_shape', 'common_trunk')
    try: BASE['inner'](s, opt)
    finally:
        B.cached = c
        for (m, k), v in zip(mine, old): setattr(m, k, v)
def cabin(s, opt):
    """The shared one with the pieces of an open two-seater: nothing overhead, no back seat, five dials."""
    import common_trunk as TK
    K = own('dash'); old = TK.shelf, TK.window_frame; TK.shelf, TK.window_frame = K.box, K.small
    try: fresh(BASE['cabin'], s, opt)
    finally: TK.shelf, TK.window_frame = old
    drop(s, 'headliner', 'visors', 'part_bench_cushion', 'part_bench_back', 'trim_rear_window', 'needle_speed', 'needle_temp', 'needle_fuel', 'light_dome'); s.add('light_dome', K.lining()[4], K.DOME); m, w = K.needle(.042), K.needle(.0205, .0021, .006)
    for n, small, p, a in K.NEEDLES: M = K.CLM @ xf(p); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.eye(4); R[:2, :2] = [[c, -q], [q, c]]; M = M @ R; s.add(n, (w if small else m).moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    # the spare wheel lies on the trunk mat, face up, under its clamp
    M = K.SPARE; bpy.context.view_layer.update(); drop(s, 'tire_spare', 'part_wheel_spare') if 'part_wheel_spare' in s.o else None
    if 'rim' in s.me: s.inst('part_wheel_spare', s.me['rim'], M); s.add('tire_spare', s.spare.moved(M), None, 'part_wheel_spare', M); s.add('spare_clamp', K.clamp())
def finish(s, opt): __import__('magpie_finish').finish(s, B.screw)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, cabin=cabin, finish=finish)
