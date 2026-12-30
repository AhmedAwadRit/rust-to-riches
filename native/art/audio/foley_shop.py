"""Car bodies, the building and its machines, footsteps, paper and money, and the interface."""
from synth import *
from foley_tools import own, again, click, clicks, strokes, creak, rub, set_down, motor, glug, RATCHET, WRENCH, BREAKER, SOCKET, HUB, IRON, SHEET, BENCH, SLAB, TRAY, EDGE, CHAIN, BOLT

_r = own("car")
DOOR = panel(1.05, 0.75, 0.0055, _r, 0.045, 60, 2600, tilt=0.35)
HOOD = panel(1.35, 1.10, 0.0050, _r, 0.040, 70, 2600, tilt=0.35)
GLASS = lump(420, 3800, 14, _r, 0.05, 0.03, 0.2, 0.3)
LATCH = lump(1100, 6500, 16, _r, 0.022, 0.04, 0.1, 0.07)
FRAME = lump(75, 420, 14, _r, 0.09, 0.05, 0.2, 0.6)
K = dict(bus="Tools", group="car")

def slam(r, panel_, w, low, gain=1.0, rattle=0.4, tail=0.55):
    """Air squeezed out, panel against seal, latch over its striker, then everything loose."""
    f = hits(tail, [0.0, r.uniform(.013, .02)], [1, .35], [w, w * .7]); t = np.arange(n_(tail)) / SR
    boom = np.sin(TAU * (low * t + 9 * np.exp(-t / .02) * -.02)) * np.exp(-t / .05) * np.minimum(1, t / .004); puff = lp(r.standard_normal(n_(tail)), 420) * decay(tail, .03, .006)
    la = again(LATCH, r)(hits(tail, [.004, .019, .031], [1, .7, .25], .00016)); ra = again(GLASS, r)(grit(tail, 170, r, np.exp(-t / .07) * (t > .012), .0002)) + .5 * LATCH(grit(tail, 90, r, np.exp(-t / .09) * (t > .02), .0002))
    return gain * (1.5 * again(panel_, r)(f) + 1.0 * FRAME(f) + .30 * boom + .35 * puff + 1.0 * la + rattle * ra)

@snd("door_close", n=5, db=-6, dur=(.2, .9), cen=(150, 2200), **K)
def _(r, i): return room(put(.75, (rub(.09, [0, .4, 1], r, 200, 1100) * .02, 0, 1), (slam(r, DOOR, .0032, 62), .085, 1)), r, .10, tail=.25)
@snd("door_open", n=5, db=-10, dur=(.4, 1.3), cen=(350, 4200), about="Handle, latch, hinge, check strap.", **K)
def _(r, i):
    s = .55; hinge = creak(r, s, r.uniform(120, 150), r.uniform(60, 85), LATCH.scale(.40, .7) + FRAME.scale(2.6, .6), .30, .06, .22, .0003) * (.6 + .4 * wander(s, r, 7)).clip(0)
    return put(1.1, (again(LATCH, r)(hits(.2, [0, .012, .05], [.6, .3, 1], [.0004, .0003, .0002])) + again(DOOR, r)(hits(.2, .05, 1, .0015)) * .8, 0, 1), (hinge, .13, .55), (FRAME(hits(.2, 0, 1, .002)) * .8 + LATCH(hits(.2, [0, .008], [.3, .2], .0004)), .72 + r.uniform(-.05, .05), .8))
@snd("hood_open", n=3, db=-9, dur=(.7, 2.0), cen=(250, 4000), about="Cable, pop, safety catch, a dry hinge, the stay.", **K)
def _(r, i):
    pop = again(HOOD, r)(hits(.4, 0, 1, .002)) * 1.2 + LATCH(hits(.4, [0, .009], [.8, .4], .0002)); hinge = creak(r, .7, r.uniform(80, 110), r.uniform(150, 210), LATCH.scale(.36, .8) + FRAME.scale(2.4, .6), .2, .35, .22, .0003) * (.6 + .5 * wander(.7, r, 6)).clip(0)
    return put(1.8, (pop, 0, 1), (LATCH(hits(.2, [0, .02], [.7, 1], .0002)), .30, .8), (hinge, .42, .5), (WRENCH(hits(.3, [0, .05, .09], [.8, .5, .3], .0003)) * .5 + HOOD(hits(.3, .09, 1, .002)) * .4, 1.24, .9))
@snd("hood_close", n=4, db=-5, dur=(.3, 1.1), cen=(120, 2000), **K)
def _(r, i): return room(put(.9, (rub(.12, [0, .4, 1], r, 150, 900) * .03, 0, 1), (slam(r, HOOD, .0042, 48, 1, .55, .7), .11, 1)), r, .12, tail=.3)
@snd("hatch_open", n=3, db=-10, dur=(.6, 1.8), cen=(300, 4500), **K)
def _(r, i):
    s = 1.0; strut = sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 700, 2600 + 1500 * t)) * ramp(s, (0, 0), (.08, .8), (.75, .5), (s, 0)) * .05
    return put(1.5, (LATCH(hits(.2, [0, .011], [.6, 1], .0002)) + again(DOOR, r).scale(1.2)(hits(.2, .011, 1, .0018)), 0, 1), (strut, .10, 1), (FRAME(hits(.3, 0, 1, .003)) + GLASS(hits(.3, 0, .5, .001)) * .4, 1.02, .6))
@snd("hatch_close", n=4, db=-6, dur=(.2, .9), cen=(140, 2400), **K)
def _(r, i): return room(put(.8, (slam(r, DOOR.scale(1.15), .0034, 56, 1, .9, .6), .02, 1)), r, .11, tail=.25)
@snd("latch", n=5, db=-12, dur=(.03, .35), cen=(900, 6000), **K)
def _(r, i): return again(LATCH, r)(hits(.25, [0, r.uniform(.04, .07)], [.6, 1], .0002)) + again(FRAME, r).scale(3)(hits(.25, .055, .6, .0008))
@snd("handbrake", n=4, db=-11, dur=(.25, .9), cen=(900, 6000), about="Pulled up over its teeth, the cable stretching.", **K)
def _(r, i):
    k = int(r.integers(5, 8)); t = np.linspace(.02, .42, k) ** 1.0 + r.uniform(-.008, .008, k); b = LATCH.scale(.8); return put(.7, *[(again(b, r)(hits(.08, [0, .003], [1, .4], .0002)) + FRAME.scale(2.5)(hits(.08, 0, .5, .001)), x, .55 + .45 * j / k) for j, x in enumerate(t)], (creak(r, .34, 70, 130, FRAME.scale(3) + BREAKER, .05, .3, .3), .1, .35))
@snd("handbrake_off", n=3, db=-11, dur=(.08, .5), cen=(300, 5000), **K)
def _(r, i): return put(.4, (LATCH(hits(.1, 0, .6, .0002)), 0, .7), (FRAME.scale(1.8)(hits(.25, [0, .02], [1, .3], .0015)) + LATCH.scale(.7)(hits(.25, 0, .6, .0004)), .10, 1))
@snd("ignition_key", n=3, db=-15, dur=(.1, .6), cen=(1200, 7500), **K)
def _(r, i): return put(.4, (rub(.09, [0, 1, .6, 0], r, 2500, 8000, .8, 200) * .05, 0, 1), (again(LATCH, r).scale(1.4)(hits(.1, 0, 1, .00015)), .15, .7), (again(LATCH, r).scale(1.1)(hits(.1, [0, .006], [1, .4], .0002)), .27, 1))
@snd("gear_shift", n=4, db=-13, dur=(.1, .5), cen=(200, 3000), about="A healthy change: rod, gate, home.", **K)
def _(r, i): return put(.4, (FRAME.scale(3)(hits(.1, 0, 1, .0012)) + LATCH.scale(.6)(hits(.1, 0, .3, .0004)), 0, .5), (rub(.09, [0, 1, .3], r, 500, 2200) * .03, .03, 1), (HUB(hits(.2, [0, .011], [1, .4], .0009)) + LATCH.scale(.6)(hits(.2, 0, .4, .0004)), .12, 1))

# ---------- the building ----------

SHUT = panel(3.0, 0.10, 0.0012, _r, 0.022, 70, 6500, low=130)
@snd("shutter_loop", db=-8, loop=True, dur=(2, 7), cen=(500, 4500), bus="Ambience", group="shop", near=5, far=70, start="shutter_start", about="Slats over the guides, a barrel turning above.")
def _(r, i):
    s = 4.2; n = n_(s); k = int(7.5 * s); t = (np.arange(k) + r.uniform(-.12, .12, k) + .5) * s / k; a = r.uniform(.35, 1, k); ts = np.concatenate([t + d + r.uniform(0, .012, k) for d in (0, .013, .031)]); am = np.concatenate([a, a * r.uniform(.2, .8, k), a * r.uniform(.1, .5, k)])
    y = around(SHUT, hits(n, ts, am, .0003)) + .5 * around(SHUT, grit(n, 260, r, 1 + .4 * wander(n, r, 5), .0002)); barrel = shape(r.standard_normal(n), lambda f: band(f, 45, 260)) * (1 + .4 * wander(n, r, 4))
    return y + .06 * barrel + .25 * around(CHAIN, hits(n, (t[::1] + .06) % s, a * .5, .0002)) + .15 * around(lambda x: HUB(x), stickslip(n, 31, r, .5, .0008))
@snd("shutter_start", n=2, db=-8, dur=(.2, 1.0), cen=(250, 4500), bus="Ambience", group="shop", near=5, far=70)
def _(r, i): return put(.7, (LATCH.scale(.7)(hits(.3, [0, .018], [1, .6], .0003)), 0, 1), (SHUT(hits(.5, [0, .03, .05, .09, .14], [1, .6, .7, .4, .3], .0005)), .12, .9))
@snd("shutter_stop", n=3, db=-4, dur=(.4, 1.6), cen=(150, 3500), bus="Ambience", group="shop", near=6, far=80, about="Bottom rail on the concrete.")
def _(r, i):
    t = np.arange(n_(1.0)) / SR; return room(put(1.2, (SHUT(hits(1.0, [0, .012, .03], [1, .6, .5], .0006)) * 1.1 + SLAB(hits(1.0, 0, 1, .004)) * 2.5 + FRAME(hits(1., [0, .05], [1, .4], .003)) * 1.4 + SHUT(grit(1.0, 220, r, np.exp(-t / .16), .0003)) * .7, 0.01, 1)), r, .16, .5)
@snd("shutter_top", n=2, db=-8, dur=(.2, 1.2), cen=(250, 4000), bus="Ambience", group="shop", near=5, far=70)
def _(r, i): return room(put(.8, (SHUT(hits(.6, [0, .02, .06, .11], [1, .5, .5, .2], .0006)) + IRON(hits(.6, 0, 1, .0009)) * 1.2, 0, 1)), r)

SW = plastic(900, 5200, 12, _r) + lump(500, 2600, 8, _r, .05, .03, 0, .1)
@snd("switch", n=5, db=-12, dur=(.015, .2), cen=(1000, 6000), bus="Tools", group="shop", near=2, far=18, about="An old toggle on a steel plate.")
def _(r, i): return again(SW, r)(hits(.14, [0, r.uniform(.005, .009)], [.35, 1], [.0002, .00012])) + again(EDGE, r)(hits(.14, .007, .35, .0001)) * .5
def buzz(n, r, am=.15):
    """Ballast hum: twice the mains and everything above it, a little unsteady."""
    t = np.arange(n) / SR; y = sum(a * np.sin(TAU * 120 * k * t + p) for k, a, p in ((1, 1, 0), (2, .6, 1), (3, .35, 2), (4, .3, .5), (5, .2, 1), (6, .16, 2), (8, .12, 0), (10, .09, 1), (13, .06, 2), (17, .05, 0), (22, .03, 1)))
    return y * (1 + am * wander(n, r, 5)) * .3 + .05 * shape(r.standard_normal(n), lambda f: band(f, 1500, 6500)) * (1 + .8 * np.sin(TAU * 120 * t))
@snd("lamp_loop", db=-24, loop=True, dur=(2, 6), cen=(120, 1500), bus="Ambience", group="shop", near=1.5, far=12, start="lamp_start", about="The honest fluorescent.")
def _(r, i): return buzz(n_(4.0), r)
@snd("lamp_flicker", n=4, db=-20, dur=(.1, .9), cen=(300, 6500), bus="Ambience", group="shop", near=1.5, far=12)
def _(r, i):
    s = .6; e = np.zeros(n_(s)); [e.__setitem__(slice(n_(a), n_(a + d)), g) for a, d, g in zip(np.sort(r.uniform(0, .45, 4)), r.uniform(.03, .1, 4), r.uniform(.4, 1, 4))]; return lp(e, 90, 1) * buzz(n_(s), r) * 1.5 + GLASS.scale(2.4, .5)(hits(s, np.sort(r.uniform(0, .4, 3)), [1, .4, .7], .0001))
@snd("lamp_start", n=3, db=-17, dur=(.8, 2.6), cen=(200, 6500), bus="Ambience", group="shop", near=1.5, far=14, about="Tink, tink, buzz, on.")
def _(r, i):
    s = 1.7; e = np.zeros(n_(s)); at = np.cumsum(r.uniform(.12, .3, 4)); [e.__setitem__(slice(n_(a), n_(a + r.uniform(.03, .08))), r.uniform(.5, 1)) for a in at]; last = at[-1] + .16; e[n_(last):] = .75; e *= ramp(s, (0, 1), (s - .25, 1), (s, 0))
    return lp(e, 80, 1) * buzz(n_(s), r) + GLASS.scale(2.4, .6)(hits(s, np.r_[at, last], r.uniform(.4, 1, 5), .0001))

def piston(s, r, rps, loop=True, f=None):
    n = n_(s); th = np.cumsum(np.full(n, rps) if f is None else f) / SR
    if loop: th *= round(th[-1]) / th[-1]
    hit_ = np.flatnonzero(np.diff(np.floor(2 * th)) > 0) / SR; a = r.uniform(.8, 1, len(hit_)); a[1::2] *= .7; x = hits(n, hit_, a, .003); c = hits(n, hit_ + .006, a, .0004); fl = (lambda b, v: around(b, v)) if loop else (lambda b, v: b(v))
    snort = shape(r.standard_normal(n), lambda q: band(q, 180, 1400)) * np.clip(np.sin(TAU * 2 * th + 1), 0, 1) ** 3
    tank = Body([62, 118, 171, 236, 340, 505, 710], [.05, .05, .04, .03, .03, .02, .02], [1, .9, .8, .6, .5, .4, .3]); return fl(tank, x) * 1.6 + fl(IRON, c) * .35 + .16 * snort
@snd("compressor_loop", db=-11, loop=True, dur=(2, 6), cen=(120, 1800), bus="Ambience", group="shop", near=4, far=50, start="compressor_start", stop="compressor_stop")
def _(r, i): s = 4.0; return around(lambda x: hp(x, 60), piston(s, r, 13.5)) * .8 + motor(s, 29, r, ((1, .5), (2, .6), (4, .2), (8, .08)), .5) * .06 + .09 * shape(r.standard_normal(n_(s)), lambda f: band(f, 700, 3500))
@snd("compressor_start", n=1, db=-11, dur=(.4, 1.5), cen=(100, 2500), bus="Ambience", group="shop", near=4, far=50)
def _(r, i): s = .9; f = 13.5 * (1 - np.exp(-np.arange(n_(s)) / SR / .18)); return put(s, (SW(hits(.1, 0, 1, .0003)) * 1.2, 0, 1), (piston(s, r, 13.5, False, f) * swell(s, .05, .12), .02, 1))
@snd("compressor_stop", n=1, db=-11, dur=(.6, 2.2), cen=(300, 6000), bus="Ambience", group="shop", near=4, far=50, about="Runs down, then the unloader valve sighs.")
def _(r, i): s = .8; f = 13.5 * np.exp(-np.arange(n_(s)) / SR / .22); return put(1.8, (piston(s, r, 13.5, False, f) * ramp(s, (0, 1), (.4, .7), (s, 0)), 0, 1), (sweep(r.standard_normal(n_(1.2)), lambda q, t: band(q, 900, 8000 - 4500 * t)) * decay(1.2, .28, .008) * .5, .35, 1))
@snd("fridge_loop", db=-21, loop=True, dur=(4, 9), cen=(90, 900), bus="Ambience", group="shop", near=1.5, far=12, start="fridge_start", stop="fridge_stop")
def _(r, i): s = 6.0; n = n_(s); return motor(s, 29.5, r, ((2, .45), (4, .4), (6, .3), (8, .2), (12, .1)), .7) * (1 + .15 * wander(n, r, .6)) + .22 * shape(r.standard_normal(n), lambda f: band(f, 90, 700)) + .5 * around(TRAY.scale(.5, .1), grit(n, 40, r, width=.0005))
@snd("kettle_loop", db=-15, loop=True, dur=(3, 8), cen=(300, 3500), bus="Ambience", group="shop", near=1.5, far=14, stop="kettle_off", about="Coming to the boil.")
def _(r, i): s = 5.0; n = n_(s); return .5 * glug(r, s, 190, 1.6, 6.5, True, 3200) + .30 * shape(r.standard_normal(n), lambda f: band(f, 250, 1400)) * (1 + .3 * wander(n, r, 6)) + .10 * shape(r.standard_normal(n), lambda f: band(f, 1800, 7000)) * (1 + .3 * wander(n, r, 3))
@snd("kettle_off", n=2, db=-13, dur=(.05, .7), cen=(600, 5000), bus="Ambience", group="shop", near=1.5, far=14)
def _(r, i): return put(.5, (SW(hits(.2, [0, .008], [1, .5], .0002)), 0, 1), (glug(r, .4, 60, 2, 6, env=[1, .5, .2, 0])[:n_(.45)], .01, .12))
@snd("radio_static", db=-26, loop=True, dur=(3, 9), cen=(400, 3500), bus="Music", group="shop", near=1.5, far=16, about="Between stations.")
def _(r, i): s = 5.0; n = n_(s); return shape(r.standard_normal(n), lambda f: band(f, 350, 3600)) * (1 + .4 * wander(n, r, 2)) + .4 * around(lambda x: bp(x, 400, 3000), grit(n, 25, r, power=1.2, width=.0002)) * 3 + .1 * buzz(n, r)
@snd("radio_switch", n=2, db=-16, dur=(.03, .6), cen=(600, 5500), bus="Tools", group="shop", near=1.5, far=12)
def _(r, i): return put(.4, (SW.scale(1.3)(hits(.1, 0, 1, .0002)), 0, 1), (bp(r.standard_normal(n_(.3)), 400, 3500) * decay(.3, .06, .01), .012, .07))

# ---------- things in the garage that hands use ----------

@snd("shutter_button", n=4, db=-13, dur=(.03, .3), cen=(500, 5000), bus="Tools", group="shop", near=2, far=18, about="A sprung push button in a steel box, and the contactor behind it.")
def _(r, i): return put(.22, (again(SW, r).scale(.75)(hits(.15, [0, .006], [.4, 1], [.0004, .0002])), 0, 1), (again(HUB, r).scale(1.6)(hits(.18, [0, .009], [1, .45], .0005)) * .8 + again(EDGE, r)(hits(.18, .001, .3, .0002)) * .4, r.uniform(.022, .032), 1))
@snd("shutter_halt", n=3, db=-9, dur=(.3, 1.2), cen=(200, 4000), bus="Ambience", group="shop", near=5, far=70, about="Stopped on the way: the brake bites, the slats swing out.")
def _(r, i):
    ts = np.cumsum(np.r_[.03, r.uniform(.05, .11, 6)]); return room(put(.9, (HUB(hits(.4, [0, .012], [1, .5], .0012)) * 1.5 + IRON(hits(.4, 0, .6, .001)), 0, 1), (SHUT(hits(.8, ts, np.exp(-ts / .16), .0006)), 0, 1.1)), r, .12, tail=.25)

LEAF = wood(75, 1500, 26, _r, .05, .8); KNOB = LATCH.scale(.85)
def hinge(r, s, f0, f1): return creak(r, s, f0, f1, KNOB.scale(.5) + LEAF.scale(1.8, .7), .2, .3, .3, .0003) * np.sin(np.pi * np.linspace(0, 1, n_(s))) ** 1.3 * (.5 + .5 * wander(s, r, 6)).clip(0)
@snd("office_door_open", n=3, db=-12, dur=(.4, 1.2), cen=(300, 4500), bus="Tools", group="shop", about="Handle down, latch out, the leaf lets go of the frame, a dry hinge.")
def _(r, i): return put(.95, (again(KNOB, r)(hits(.2, [0, .022, .075], [.5, .35, 1], [.0004, .0003, .00025])), 0, 1), (again(LEAF, r)(hits(.3, 0, 1, .002)) * .7, .078, 1), (hinge(r, .66, 95, 70), .12, .5))
@snd("office_door_swing", n=3, db=-20, dur=(.3, 1.0), cen=(250, 4500), bus="Tools", group="shop", about="Only the hinge, on its way back.")
def _(r, i): return hinge(r, .66, 72, 105)
@snd("office_door_shut", n=4, db=-8, dur=(.15, 1.0), cen=(130, 2500), bus="Tools", group="shop", about="A wooden leaf with a pane in it meets its frame, the latch falls in.")
def _(r, i):
    f = hits(.5, [0, r.uniform(.014, .02)], [1, .3], [.0024, .0018]); return room(put(.7, (again(LEAF, r)(f) * 1.6 + FRAME(f) * .7 + again(GLASS, r)(grit(.5, 90, r, decay(.5, .06), .0002)) * .35, 0, 1), (again(KNOB, r)(hits(.2, [0, .013], [.6, 1], .0002)), .004, .8)), r, .12, tail=.25)

CASE = panel(1.25, .56, .010, _r, .09, 40, 1500, tilt=.4); JARS = lump(1500, 6200, 16, _r, .006, .12, .1, .06)
def jars(r, s, k, tau): ts = np.sort(r.exponential(tau, k)); ts = ts[ts < s * .8]; return again(JARS, r)(hits(s, ts, np.exp(-ts / tau / 2) * r.uniform(.3, 1, len(ts)), .00012))
@snd("fridge_open", n=3, db=-15, dur=(.15, 1.0), cen=(200, 4500), bus="Tools", group="shop", near=2, far=18, about="The rubber seal lets go, jars in the door shift.")
def _(r, i): return put(.7, (lp(r.standard_normal(n_(.16)), 1300) * swell(.16, .035, .1) * .16 + CASE(hits(.16, .035, .5, .004)), 0, 1), (jars(r, .5, 5, .09), .07, .22))
@snd("fridge_shut", n=4, db=-12, dur=(.15, 1.0), cen=(90, 3500), bus="Tools", group="shop", near=2, far=18, about="Enamel on rubber: a soft thud, a puff, then the jars.")
def _(r, i): return put(.8, (CASE(hits(.4, 0, 1, .005)) * 1.6 + FRAME(hits(.4, 0, 1, .006)) * .9 + lp(r.standard_normal(n_(.4)), 700) * decay(.4, .03, .004) * .22, 0, 1), (jars(r, .6, 7, .08), .012, .28))
@snd("fridge_start", n=1, db=-21, dur=(.5, 2.0), cen=(80, 2000), bus="Ambience", group="shop", near=1.5, far=12, about="The thermostat clicks, the motor leans on its springs.")
def _(r, i): s = 1.2; return put(s, (SW(hits(.1, 0, 1, .0003)) * .5, 0, 1), (motor(s - .05, 29.5, r, ((2, .45), (4, .4), (6, .3), (8, .2))) * swell(s - .05, .3, .35), .03, 1), (FRAME(hits(.6, [0, .09, .17], [1, .5, .25], .006)), .05, .5))
@snd("fridge_stop", n=1, db=-18, dur=(.4, 2.0), cen=(60, 1500), bus="Ambience", group="shop", near=1.5, far=12, about="It shudders to rest, as old ones do.")
def _(r, i): ts = np.arange(7) * .085 + .02; return put(1.2, (motor(.4, 27.5, r, ((2, .45), (4, .4), (6, .3))) * ramp(.4, (0, 1), (.12, .6), (.4, 0)), 0, 1), (FRAME(hits(1.1, ts, np.exp(-ts / .2), .007)) + TRAY.scale(.5, .1)(hits(1.1, ts, np.exp(-ts / .15), .0008)) * .15, 0, 1.2))

BASIN = lump(190, 2400, 18, _r, .07, .05, .4, .3)                                          # ceramic, as the model shows it: hard, thick and quickly quiet
def water(s, r, loop=True, k=1.0):
    n = n_(s); jet = shape(r.standard_normal(n), lambda f: band(f, 1100, 7500, .5) + .5 * band(f, 300, 1100)) * (1 + .22 * wander(n, r, 9) + .10 * wander(n, r, 33)); g = glug(r, s, 120, .9, 3.6, loop, 6500)[:n]; b = (lambda x: around(BASIN, x)) if loop else BASIN
    parts = (jet, 1.0), (g, .75), (b(grit(n, 900, r, width=.00018)), .45), (glug(r, s, 16, 4, 9, loop, 1500)[:n], .35)      # by level: the stream leads
    return k * sum(x * g_ / (x.std() + 1e-9) for x, g_ in parts) * .1
@snd("tap_loop", db=-17, loop=True, dur=(3, 8), cen=(900, 5000), bus="Ambience", group="shop", near=1.5, far=16, start="tap_open", stop="tap_close", about="A stream into a deep ceramic sink, the drain swallowing.")
def _(r, i): return water(5.0, r)
@snd("tap_open", n=2, db=-17, dur=(.4, 1.5), cen=(700, 5500), bus="Ambience", group="shop", near=1.5, far=16, about="The spindle squeaks, the pipe coughs, water.")
def _(r, i): s = .9; return put(s, (creak(r, .22, 260, 380, KNOB, .3, .8, .2, .0002) * swell(.22, .04, .08), 0, .35), (water(s - .1, r, False) * ramp(s - .1, (0, 0), (.06, .9), (.10, .3), (.2, .8), (.6, 1), (s - .1, 0)), .10, 1))
@snd("tap_close", n=2, db=-17, dur=(.6, 2.6), cen=(400, 5000), bus="Ambience", group="shop", near=1.5, far=16, about="Shut off, the drain drinks the rest, a few last drops.")
def _(r, i):
    drops = [(bubble(r.uniform(2.0, 3.2), r, .15) + BASIN(hits(.15, 0, .4, .0004)), t, g) for t, g in zip((.62, .93, 1.45 + r.uniform(0, .2)), (.5, .35, .25))]
    return put(1.9, (water(.5, r, False) * ramp(.5, (0, 1), (.16, .7), (.32, .12), (.5, 0)), 0, 1), (creak(r, .2, 380, 250, KNOB, .8, .3, .2, .0002) * swell(.2, .05, .06), .10, .3), (glug(r, .9, 26, 4, 11, env=[.6, 1, .6, .2, 0])[:n_(1.1)], .25, .5), *drops)

@snd("lamp_tick", n=5, db=-19, dur=(.03, .3), cen=(300, 7500), bus="Ambience", group="shop", near=1.5, far=14, about="A tired tube catches: a tick in the glass, a breath of hum.")
def _(r, i): s = .16; return again(GLASS.scale(2.4, .6), r)(hits(s, [0, r.uniform(.004, .012)], [1, .4], .0001)) + buzz(n_(s), r) * ramp(s, (0, 0), (.006, .8), (.05, .5), (s, 0)) * .6

# ---------- what the driver operates. cabin: heard inside the car wherever it sits, no door is in the way ----------

C_ = dict(bus="Tools", group="car", near=2.0, far=12, cabin=True)
RELAY = lump(2100, 9000, 12, _r, .018, .02, .05, .05); CAN = plastic(800, 2600, 7, _r); DASH = lump(260, 900, 8, _r, .10, .02, .3, .4)
def relay(r, k, w, second): f = hits(.06, [0, r.uniform(.0016, .0024)], [1, second], [w, w * .8]); return (again(RELAY, r).scale(k)(f) + again(CAN, r).scale(k)(f) * .30 + DASH(f) * .14) * swell(.06, .0002, .03)
@snd("signal_on", n=4, db=-20, dur=(.01, .08), cen=(1500, 7000), about="The relay behind the dash pulls in.", **{**C_, "pitch": .008})
def _(r, i): return relay(r, 1.0, .00012, .45)
@snd("signal_off", n=4, db=-23, dur=(.01, .08), cen=(1000, 6000), about="It lets go again: lower, softer.", **{**C_, "pitch": .008})
def _(r, i): return relay(r, .80, .00019, .25)

LIP = lump(85, 620, 9, _r, .16, .03, .5, .4)
@snd("wiper_sweep", n=5, db=-20, dur=(.5, .62), cen=(250, 3000), about="One stroke: the lip flips over, then rubber on glass, the motor behind it. Number four squeaks a little.", **{**C_, "pitch": .015})
def _(r, i):
    s = .60; n = n_(s); u = np.linspace(0, 1, n); v = np.sin(np.pi * np.clip((u - .05) / .93, 0, 1)) ** .8
    lip = LIP(hits(.2, [.006, .020], [1, .45], [.0045, .003])) + lp(r.standard_normal(n_(.2)), 1500) * decay(.2, .012, .004) * .10
    glide = rub(s, v[::200], r, 520, 3300, .35, 45); m = motor(s, 36, r, ((1, .5), (2, .6), (4, .35), (9, .22), (18, .10))) * (.35 + .65 * v) * swell(s, .05, .09)
    sq = squeal(s, 1500 + 260 * np.sin(np.pi * u) + r.uniform(-60, 60), r, .5) * np.clip(np.sin(np.pi * (u - .52) / .22), 0, 1) ** 2 * (u > .52) * (u < .74) if i == 3 else 0
    return put(s, (lip, 0, 1), (glide / (glide.std() + 1e-9) * .055 + m / (m.std() + 1e-9) * .040 + sq * .022, 0, 1))

SEAL = lump(170, 1150, 9, _r, .09, .02, .5, .4); FELT = lambda f: band(f, 260, 2400, .5); GEAR = LATCH.scale(.62) + FRAME.scale(3.2, .5)
@snd("window_wind", db=-18, loop=True, dur=(3, 6), cen=(350, 3500), stop="window_stop", about="Cranked by hand, one turn a second: small teeth, glass in felt.", **C_)
def _(r, i):
    s = 4.0; n = n_(s); t = np.arange(n) / SR; hand = 1 + .38 * np.cos(TAU * t) + .12 * np.cos(TAU * 2 * t + 1); k = 11 * 4; th = np.arange(k) / 11; ts = (th - .38 / TAU * np.sin(TAU * th) + r.uniform(-.004, .004, k)) % s      # the wrist is quicker on the way down
    teeth = around(GEAR, hits(n, np.sort(ts), r.uniform(.45, 1, k), .0006)); felt = shape(r.standard_normal(n), FELT) * hand ** 1.4 * (1 + .18 * wander(n, r, 11)); slack = around(again(DOOR, r), hits(n, np.arange(4) + .52 + r.uniform(-.03, .03, 4), r.uniform(.5, 1, 4), .003))
    return felt / felt.std() * .05 + teeth / teeth.std() * .045 + slack / slack.std() * .012
@snd("window_stop", n=3, db=-17, dur=(.06, .45), cen=(110, 1800), about="The glass meets its rubber, softly.", **C_)
def _(r, i): return again(SEAL, r)(hits(.3, [0, r.uniform(.012, .018)], [1, .3], [.0028, .002])) + again(GLASS, r)(hits(.3, .002, 1, .0010)) * .35 + lp(r.standard_normal(n_(.3)), 1800) * decay(.3, .010, .003) * .12
def lifter(s, r, base=52):
    n = n_(s); m = motor(s, base, r, ((1, .35), (2, .5), (3, .3), (8, .55), (9, .25), (16, .3), (24, .12))) * (1 + .16 * wander(n, r, 2.5)); w = shape(r.standard_normal(n), FELT) * (1 + .2 * wander(n, r, 8)); return m / m.std() * .055 + w / w.std() * .030
@snd("window_motor", db=-16, loop=True, dur=(3, 6), cen=(200, 2200), start="window_motor_start", stop="window_motor_stop", about="A small, tired motor in the door.", **C_)
def _(r, i): return lifter(4.0, r) + around(GEAR, hits(4.0, (np.arange(52) + r.uniform(-.1, .1, 52) + .5) / 13, r.uniform(.3, 1, 52), .0008)) * .02
@snd("window_motor_start", n=2, db=-16, dur=(.1, .4), cen=(250, 4500), about="The rocker clicks, the motor leans into it.", **C_)
def _(r, i): return put(.32, (again(SW, r).scale(1.2)(hits(.08, 0, 1, .0002)), 0, .5), (lifter(.30, r) * swell(.30, .10, .09), .012, 1))
@snd("window_motor_stop", n=2, db=-15, dur=(.1, .6), cen=(110, 1800), about="The glass is home, the motor strains for a moment and is let go.", **C_)
def _(r, i): return put(.42, (again(SEAL, r)(hits(.3, [0, .015], [1, .3], [.0028, .002])), 0, 1), (lifter(.2, r, 40) * ramp(.2, (0, 1), (.07, .8), (.2, 0)), 0, 1.2))

# ---------- footsteps ----------

GRATE = panel(0.55, 0.35, 0.0035, _r, 0.022, 60, 6000, low=170); PLANK = wood(85, 1300, 24, _r, .05, .5)
def step(r, pace, floor, bg, thud, mid, scuff_lo, scuff_hi, scuff, extra=None):
    """A work boot: heel, roll, ball of the foot, a little scuff. pace: walk, run or crouch."""
    w, roll, toe, sc, soft = {"walk": (.0022, .105, .42, 1.0, 1.0), "run": (.0016, .055, .75, 1.3, 1.5), "crouch": (.0042, .150, .60, .75, .7)}[pace]; roll *= r.uniform(.85, 1.15); s = .42
    f = hits(s, [.006, .006 + roll], [1, toe * r.uniform(.8, 1.2)], [w, w * 1.4]); body = lump(75, 260, 7, r, .16, .03, .3, .5); y = .22 * thud * body(f) * soft + .55 * bg * again(floor, r)(hits(s, [.006, .006 + roll], [1, toe], w * .6)) * soft
    tap = bp(r.standard_normal(n_(s)), 350, 2600) * (decay(s, .010 if pace != "crouch" else .022, .001) + toe * .6 * np.roll(decay(s, .014, .003), n_(roll))); sl = {"walk": .11, "run": .08, "crouch": .16}[pace]
    y += mid * .26 * tap * (soft if pace != "crouch" else 1.0) + put(s, (rub(sl, [0, .7, 1, .5, 0], r, scuff_lo, scuff_hi, .5, 150) * .085 * scuff * sc, roll * .7, 1)); return y if extra is None else y + extra(s, roll, soft)
def _concrete(r, p): return step(r, p, SLAB, 1.0, .9, 1.2, 1400, 7000, 1.0)
def _oily(r, p): return step(r, p, SLAB, .9, .9, .8, 700, 3200, .7, lambda s, roll, k: put(s, (lp(grit(.09, 900, r, np.linspace(1, .1, n_(.09)), .00012), 7000) * .10, .012, 1), (lp(grit(.12, 1100, r, np.linspace(.2, 1, n_(.12)) ** 2, .0001), 8500) * .13 + sum(put(.12, (bubble(r.uniform(1.0, 2.4), r, .03), r.uniform(0, .1), .02)) for _ in range(5)), roll + .06, 1)))
def ring(b, w, g): return lambda r: (lambda s, roll, k: g * k * again(b, r)(hits(s, [.006, .009, .006 + roll], [1, .4, .5], w)))
def _metal(r, p): return step(r, p, GRATE, .6, .5, .8, 1600, 7500, .8, ring(GRATE + EDGE.scale(.8, .3), .00045 if p != "crouch" else .0009, 1.5)(r))
def _wood(r, p): return step(r, p, PLANK, .9, .8, .9, 900, 4500, .7, (lambda s, roll, k: ring(PLANK.scale(1.6), .0006, .9)(r)(s, roll, k) + put(s, (creak(r, .16, 90, 140, PLANK.scale(2.2), .1, .3, .3, .0006), roll, .35 * r.uniform(0, 1) ** 3))))
def _asphalt(r, p): return step(r, p, SLAB, .5, .9, .9, 1800, 8500, 1.2, lambda s, roll, k: put(s, (hp(grit(.05, 1500, r, np.linspace(1, .1, n_(.05))), 1500) * .16, .006, 1), (hp(grit(.10, 1300, r, swell(.10, .03, .05)), 1800) * .16, roll, 1)))
def _grass(r, p): return step(r, p, SLAB, .10, .5, .25, 900, 6000, .5, lambda s, roll, k: put(s, (sweep(r.standard_normal(n_(.26)), lambda f, t: band(f, 1100, 6500)) * swell(.26, .05, .17) * (1 + .6 * wander(n_(.26), r, 60)).clip(0) * .035, 0, 1), (grit(.2, 700, r, swell(.2, .04, .1), .00015) * .06, .02, 1)))
STEPS = dict(concrete=(_concrete, (250, 3200)), oily=(_oily, (250, 3500)), metal=(_metal, (300, 3500)), wood=(_wood, (120, 2200)), asphalt=(_asphalt, (400, 5000)), grass=(_grass, (300, 5000)))
for surf, (fn, cen) in STEPS.items():
    for pace, lev in (("walk", -17), ("run", -12), ("crouch", -24)):
        snd(f"step_{surf}_{pace}", n=6, db=lev, dur=(.06, .5), cen=cen, bus="Tools", group="steps", near=2, far=22, pitch=.06)(lambda r, i, fn=fn, pace=pace: fn(r, pace))
@snd("land", n=3, db=-11, dur=(.08, .5), cen=(100, 2500), bus="Tools", group="steps", near=2, far=22)
def _(r, i): return step(r, "run", SLAB, 1.4, 1.6, 1.2, 1200, 6000, 1.2)

# ---------- paper, money, telephone ----------

D = dict(bus="Tools", group="desk", near=1.8, far=16)
def flick(r, s=.05, lo=1800, hi=9500): return sweep(r.standard_normal(n_(s)), lambda f, t: band(f, lo * (1 + 6 * t), hi)) * decay(s, s / 4.5, .0015) * .16 + hp(grit(s, 900, r, decay(s, s / 5)), 1500) * .18
@snd("paper", n=5, db=-16, dur=(.12, .7), cen=(2000, 9000), **D)
def _(r, i): s = .4; e = swell(s, .08, .2) * (1 + .7 * wander(s, r, 18)).clip(0); return sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 1200 + 1500 * t, 8500)) * e * .05 + hp(grit(s, 700, r, e), 1200) * .10
@snd("cash", n=5, db=-10, dur=(.35, 1.1), cen=(1200, 8000), about="Notes counted with a thumb and slapped down.", **D)
def _(r, i):
    k = int(r.integers(6, 9)); t = .02 + np.cumsum(r.uniform(.042, .062, k)); return put(.9, *[(flick(r, .055), x, r.uniform(.6, 1)) for x in t], (BENCH(hits(.3, [0, .01], [1, .3], .0009)) * .5 + bp(r.standard_normal(n_(.3)), 700, 6000) * decay(.3, .010, .001) * .22, t[-1] + .12, 1))
COIN = [bar(.024, .0019, own(f"coin{k}"), .0028, n=3, most=.16).scale(k_) + lump(4200, 14000, 7, own(f"cn{k}"), .004, .08, 0, .03) for k, k_ in enumerate((.40, .46, .52, .60))]
@snd("coins", n=4, db=-14, dur=(.15, .9), cen=(4000, 13000), **D)
def _(r, i):
    y = zeros(.7)
    for c in range(3): ts, am = bounces(r.uniform(0, .10), r.uniform(.04, .08), .5, r, 6, .2); y += again(COIN[(i + c) % 4], r)(hits(.7, ts, am, .00006)) + .3 * BENCH(hits(.7, ts, am, .0005))
    return y
@snd("stamp", n=4, db=-9, dur=(.15, .6), cen=(200, 3000), about="Ink pad, then the paper.", **D)
def _(r, i): return put(.5, (bp(r.standard_normal(n_(.06)), 300, 1800) * decay(.06, .010, .002) * .12, 0, 1), (BENCH(hits(.3, 0, 1, .0014)) * 1.3 + IRON(hits(.3, 0, .5, .0006)) * .8 + SW(hits(.3, [.0, .03], [.4, .3], .0004)), .19, 1))
@snd("pen", n=5, db=-19, dur=(.3, 1.2), cen=(1500, 7500), about="Signing a name.", **D)
def _(r, i):
    s = .8; k = int(r.integers(7, 11)); e = zeros(s); at = np.sort(r.uniform(0, .66, k)); [e.__iadd__(put(s, (swell(d, .02, .03) if d > .05 else swell(d, d / 2, d / 2), a, r.uniform(.4, 1)))) for a, d in zip(at, r.uniform(.04, .13, k))]
    e = e.clip(0, 1); return (shape(r.standard_normal(n_(s)), lambda f: band(f, 1500, 6500)) * .05 + hp(BENCH.scale(2.5)(grit(s, 1500, r)), 600) * .06) * e + hp(BENCH.scale(2)(hits(s, at, .15, .0002)), 500) * .06
BELL = Body([1405, 1412, 2830, 3870, 5560, 7480, 1711, 1719, 3450, 4720, 6790], [.30, .28, .18, .13, .08, .05, .30, .27, .17, .12, .07], [1, .7, .7, .5, .35, .2, .9, .7, .65, .45, .3])
@snd("phone_ring", db=-10, loop=True, dur=(4, 8), cen=(1400, 5000), bus="Tools", group="desk", near=3, far=40, about="Two brass bells and a clapper. Two seconds on, four off.")
def _(r, i): s = 6.0; k = np.arange(int(1.9 * 40)); t = .05 + k / 40; return around(BELL, hits(s, t, r.uniform(.6, 1, len(t)), .00025)) + .5 * around(SW, hits(s, t, .5, .0003))
@snd("phone_pickup", n=3, db=-13, dur=(.05, .5), cen=(500, 5000), **D)
def _(r, i): return put(.35, (SW(hits(.2, [0, .02, .05], [1, .5, .3], .0004)) + BELL(hits(.2, 0, .02, .0004)), 0, 1), (rub(.12, [0, 1, 0], r, 800, 4000) * .02, .04, 1))
@snd("phone_down", n=3, db=-11, dur=(.08, .7), cen=(400, 4500), **D)
def _(r, i): return put(.5, (SW.scale(.8)(hits(.4, [0, .035, .05], [1, .7, .3], .0005)) * 1.2 + BENCH(hits(.4, [0, .035], [1, .6], .0012)) + BELL(hits(.4, .036, .05, .0003)), 0, 1))
CB = Body([1486, 2093, 2101, 3240, 4380, 4396, 5230, 6420, 7650, 9900, 12400], [.10, .30, .24, .12, .24, .2, .18, .12, .11, .07, .05], [.35, .8, .5, .5, .9, .6, .8, .6, .8, .7, .5])
@snd("register", n=2, db=-9, dur=(.5, 1.6), cen=(800, 6000), about="Keys, bell, drawer.", **D)
def _(r, i): return put(1.4, (SW(hits(.2, [0, .02], [1, .5], .0004)) + IRON(hits(.2, .02, 1, .0006)) * .7, 0, 1), (CB(hits(1.1, 0, 1, .00006)) * .6, .13, 1), (rub(.22, [0, 1, 1, .7], r, 350, 3000, .5, 60) * .06, .17, 1), (IRON(hits(.3, [0, .03], [1, .4], .0008)) + BENCH(hits(.3, 0, 1, .002)) * 1.5 + COIN[0](grit(.3, 90, r, decay(.3, .06), .0001)) * .5, .40, 1))
GAV = wood(420, 3600, 16, _r, .035, .12) + wood(160, 900, 8, _r, .05, .3)
@snd("hammer", n=4, db=-4, dur=(.15, 1.0), cen=(350, 3000), bus="Tools", group="desk", near=5, far=60, about="Sold.")
def _(r, i): return room(again(GAV, r)(hits(.4, [0, r.uniform(.035, .06)], [1, .22], .00028)) * 1.5 + BENCH(hits(.4, 0, 1, .0009)) * .45, r, .22, .7, 2800, .7)

# ---------- interface, all of it from things in the shop ----------

U = dict(bus="Interface", group="ui", pitch=.02)
@snd("ui_move", n=4, db=-25, dur=(.008, .09), cen=(1200, 7500), about="A fingernail on a socket.", **U)
def _(r, i): return hp(again(SW, r, .6).scale(1.5, .6, .4)(hits(.07, [0, .0016], [1, .4], .00012)), 1200) + again(SOCKET, r).scale(.8, .35, .3)(hits(.07, 0, 1, .0001)) + .03 * hp(r.standard_normal(n_(.07)), 2500) * decay(.07, .0025, .0002)
@snd("ui_select", n=3, db=-17, dur=(.02, .2), cen=(1200, 7500), about="A socket snaps onto its drive.", **U)
def _(r, i): return again(SOCKET, r).scale(.75, .7, .5)(hits(.13, [0, .0021], [1, .5], .0001)) + again(SW, r)(hits(.13, 0, 1, .0002)) * .8 + BENCH.scale(1.5)(hits(.13, 0, .5, .0008))
@snd("ui_back", n=3, db=-18, dur=(.06, .35), cen=(300, 5000), about="A drawer pushed shut.", **U)
def _(r, i): return put(.28, (rub(.10, [.3, 1, .7], r, 500, 3200, .4, 80) * .05, 0, 1), (BENCH.scale(1.4)(hits(.16, 0, 1, .0008)) * .9 + again(EDGE, r).scale(.8, .6, .5)(hits(.16, [0, .007], [1, .4], .0003)), .09, 1))
@snd("ui_confirm", n=3, db=-14, dur=(.08, .5), cen=(600, 6500), about="Two teeth of the ratchet and home.", **U)
def _(r, i): return put(.36, (click(r, RATCHET, .05), 0, .55), (click(r, RATCHET, .05), .062, .7), (HUB(hits(.2, 0, 1, .0007)) * 1.1 + again(SOCKET, r).scale(.7, .8)(hits(.2, 0, 1, .00012)), .128, 1))
@snd("ui_refuse", n=3, db=-14, dur=(.1, .45), cen=(120, 2500), about="A locked drawer, tried twice.", **U)
def _(r, i): return put(.36, *[(BENCH(hits(.18, 0, 1, .0022)) * 1.8 + again(LATCH, r).scale(.55, .35, .5)(hits(.18, [0, .009], [1, .5], .0005)), t, g) for t, g in ((0, 1), (.105, .8))])
@snd("ui_notify", n=2, db=-16, dur=(.3, 1.4), cen=(1500, 7000), about="The bell on the counter, touched once.", **U)
def _(r, i): return CB(hits(1.2, 0, 1, .00006)) * decay(1.2, .20, .0004) + again(SW, r)(hits(1.2, 0, .8, .0002)) * .7 + again(BENCH, r)(hits(1.2, 0, 1, .0008)) * .5
@snd("ui_page", n=4, db=-20, dur=(.1, .5), cen=(2000, 9000), about="A page of the notebook.", **U)
def _(r, i): s = .3; return sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 1000 + 4500 * t, 9500)) * swell(s, .10, .12) * .05 + hp(grit(s, 500, r, swell(s, .12, .1)), 1500) * .08
