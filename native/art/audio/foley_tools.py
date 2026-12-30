"""Hand tools, fasteners, parts and power tools."""
from synth import *

def own(name): return np.random.default_rng(abs(hash_(name)))
def hash_(s): return sum((i + 1) * 7919 * ord(c) for i, c in enumerate(s)) % (2 ** 31)
def again(body, r, k=0.35):
    """Same tool, struck in a slightly different place."""
    return Body(body.f * r.uniform(0.997, 1.003), body.tau * r.uniform(0.9, 1.1), body.a * r.uniform(1 - k, 1 + k, len(body.a)))

# One set of bodies, so the same ratchet sounds like the same ratchet everywhere.
_r = own("bench")
RATCHET = lump(1700, 9500, 13, _r, 0.016, 0.03, 0.0, 0.05) + bar(0.20, 0.013, _r, 0.022, 0.028, n=4).scale(gain=0.5)
WRENCH = bar(0.24, 0.009, _r, 0.009, 0.022, n=6)
BREAKER = bar(0.60, 0.019, _r, 0.020, n=7) + lump(1500, 6000, 6, _r, 0.02, 0.05)
SOCKET = lump(2600, 12000, 9, _r, 0.007, 0.06, 0.0, 0.04)
HUB = lump(140, 1900, 24, _r, 0.05, 0.05, 0.1, 0.24).scale(gain=0.6)            # bolt head sitting in a big lump of engine or suspension
IRON = lump(420, 5200, 28, _r, 0.03, 0.06, 0.1, 0.22)            # cast iron block
SHEET = panel(0.42, 0.30, 0.0011, _r, 0.022, 46, 7000)      # covers, trays, brackets
BENCH = wood(110, 1400, 18, _r, 0.06, 0.3).scale(gain=0.5)
SLAB = lump(90, 900, 14, _r, 0.10, 0.03, 0.2, 0.26).scale(gain=0.55)               # concrete floor under a dropped thing
TRAY = panel(0.30, 0.22, 0.0009, _r, 0.012, 40, 9000)
EDGE = lump(1300, 7000, 18, _r, 0.02, 0.04, 0.0, 0.08)               # the bright corner that touches first
GUN = lump(700, 7500, 26, _r, 0.022, 0.05, 0.0, 0.14)

def click(r, body, s=0.05, w=0.00007, tsk=0.25, second=0.4):
    x = hits(s, [0.001, 0.001 + r.uniform(0.0011, 0.0024)], [1, second * r.uniform(0.5, 1.2)], w)
    return again(body, r)(x) + tsk * hp(r.standard_normal(n_(s)), 3500) * decay(s, 0.0022, 0.0002) * 0.05

def clicks(r, times, amps, total, **k): return put(total, *[(click(r, RATCHET, **k), t, a) for t, a in zip(times, amps)])
def strokes(k, span, t0=0.0, skew=1.0):
    """k teeth passed at the speed of a swinging wrist: slow, fast, slow."""
    u = (np.arange(k) + 0.5) / k; return t0 + span * np.arccos(1 - 2 * u) / np.pi if skew == 1 else t0 + span * (np.arccos(1 - 2 * u) / np.pi) ** skew

def creak(r, s, f0, f1, body, amp0=0.3, amp1=1.0, jit=0.3, w=0.0003):
    n = n_(s); u = np.linspace(0, 1, n); y = body(stickslip(n, f0 * (f1 / f0) ** u, r, jit, w, amp0 + (amp1 - amp0) * u ** 1.5)); k = min(n_(.018), n // 4); y[-k:] *= .5 + .5 * np.cos(np.pi * np.arange(1, k + 1) / k); return y

@snd("ratchet_click", n=6, db=-15, dur=(0.008, 0.08), cen=(2500, 8500), about="One tooth. For code that clicks by angle.")
def _(r, i): return click(r, RATCHET, 0.06)

@snd("ratchet_back", n=5, db=-13, dur=(0.2, 0.6), cen=(2500, 8500), about="The free swing back: eight to ten teeth.")
def _(r, i):
    k = int(r.integers(8, 11)); t = strokes(k, r.uniform(0.30, 0.38)); return clicks(r, t, r.uniform(0.6, 1, k), 0.5)

def fwd(r, s=0.24):
    """The drive stroke: slack taken up, then steel under load."""
    slack = again(SOCKET, r)(hits(s, [0.002, 0.011], [0.5, 1], 0.00012)) * 0.9 + again(HUB, r)(hits(s, [0.012], 1, 0.0005)) * 0.7
    return slack + creak(r, s, 55, 95, again(BREAKER, r).scale(1.5), 0.02, 0.10, 0.45, 0.0005) + 0.012 * rub(s, [0, .5, 1, .8, 0], r, 500, 3000, 0.7, 120)

@snd("ratchet_fwd", n=5, db=-12, dur=(0.08, 0.35), cen=(700, 5500))
def _(r, i): return fwd(r)

@snd("tool_ratchet", n=6, db=-11, dur=(0.35, 0.8), cen=(1500, 8000), about="A whole stroke: pull, then the clicking swing back.")
def _(r, i):
    k = int(r.integers(7, 10)); t = strokes(k, r.uniform(0.26, 0.33), 0.25); return put(0.72, (fwd(r), 0, 1), (clicks(r, t, r.uniform(0.5, 0.9, k), 0.68), 0, 0.9))

@snd("socket_click", n=4, db=-13, dur=(0.02, 0.2), cen=(2000, 8500), about="Socket pushed onto the drive.")
def _(r, i): return put(0.16, (rub(0.05, [0, 1, .6], r, 2500, 8000), 0, 0.03), (again(SOCKET, r)(hits(0.12, [0.0, 0.0016], [1, .5], 0.00008)), 0.05, 1), (again(RATCHET, r)(hits(0.1, 0.001, 1, 0.0001)), 0.051, 0.7))

@snd("breaker_creak", n=5, db=-12, dur=(0.35, 1.1), cen=(400, 3200), pitch=0.06, about="A tight bolt that is thinking about it.")
def _(r, i):
    s = r.uniform(0.55, 0.85); return creak(r, s, r.uniform(38, 60), r.uniform(90, 170), again(BREAKER, r) + again(HUB, r).scale(1.6, 0.7), 0.15, 0.9, 0.35, 0.0004) + creak(r, s, 210, 340, HUB.scale(2.2), 0.0, 0.18, 0.2, 0.0002)

@snd("bolt_crack", n=5, db=-5, dur=(0.12, 0.7), cen=(500, 4200), about="It lets go.")
def _(r, i):
    t = r.uniform(0.09, 0.15); lead = creak(r, t, 80, 230, BREAKER, 0.1, 0.35)
    blow = hits(0.45, [0.0, r.uniform(0.007, 0.012), r.uniform(0.018, 0.03)], [1, 0.45, 0.22], [0.00022, 0.0004, 0.0006])
    b = again(BREAKER, r)(blow) * 1.2 + again(HUB, r)(blow) * 1.6 + again(IRON, r)(blow) * 0.7 + 0.16 * hp(r.standard_normal(n_(0.45)), 1200) * decay(0.45, 0.007, 0.0002)
    return room(put(0.62, (lead, 0, 0.6), (b, t, 1)), r, 0.1)

def spin(r, s, turns, loop=False):
    n = n_(s); t = np.arange(n) / SR; k = round(turns * s) / s if loop else turns; w = (0.30 + 0.70 * np.clip(0.5 + 0.5 * np.sin(TAU * k * t + r.uniform(0, 6)), 0, 1) ** 1.5)
    y = shape(r.standard_normal(n), lambda f: band(f, 1400, 6500) + 0.25 * band(f, 5000, 12000)) * w * 0.05
    y += 0.5 * SOCKET(grit(n, 240, r, w ** 2)) + 0.35 * RATCHET(grit(n, 70, r, w)); return y

@snd("bolt_spin", n=5, db=-15, dur=(0.3, 0.8), cen=(2200, 8500), about="Loose now, running out on its thread.")
def _(r, i): s = r.uniform(0.45, 0.62); return spin(r, s, r.uniform(5, 7)) * swell(s, 0.05, 0.14)
@snd("bolt_spin_loop", db=-17, loop=True, dur=(1, 3), cen=(2200, 8500))
def _(r, i): return around(lambda x: spin(r, 2.0, 5, True), zeros(2.0), 1)

BOLT = [bar(l, d, own("bolt%d" % k), 0.006, d * 1.6, n=5, most=0.09) + lump(3600, 13500, 11, own("bh%d" % k), 0.007, 0.05, 0, 0.03).scale(gain=1.2) for k, (l, d) in enumerate([(0.06, 0.008), (0.075, 0.010), (0.05, 0.008), (0.09, 0.012), (0.065, 0.010), (0.08, 0.010)])]
def drop(r, i, floor, fl_gain, e=0.42):
    ts, am = bounces(0.0, r.uniform(0.13, 0.19), e, r, 9, 0.15); b = BOLT[i % 6]; y = zeros(0.95)
    for t, a in zip(ts, am):
        f = hits(0.4, [0.0, r.uniform(0.0015, 0.006)], [1, r.uniform(0.3, 0.8)], [0.00006, 0.00009]); g = hits(0.4, 0, 1, 0.0005)
        y += put(0.95, (again(b, r, 0.7)(f) * 0.8 + again(floor, r)(g) * fl_gain + 0.10 * hp(r.standard_normal(n_(0.4)), 2500) * decay(0.4, 0.0016, 0.0001), t, a ** 1.1))
    roll = r.uniform(0.12, 0.3); y += put(0.95, (b(grit(roll, 160, r, np.linspace(1, 0, n_(roll)) ** 2, 0.0001)) * 0.5, ts[-1], 0.5)); return y

@snd("bolt_drop", n=6, db=-11, dur=(0.25, 1.1), cen=(2500, 10500), about="Onto concrete, two or three hops and a short roll.")
def _(r, i): return room(drop(r, i, SLAB, 0.8), r, 0.12)
@snd("bolt_drop_tray", n=5, db=-12, dur=(0.2, 1.1), cen=(1500, 9000), about="Into the magnetic tray.")
def _(r, i): return drop(r, i, TRAY.scale(1, 1, 0.7), 0.9, 0.30)

@snd("bolt_snap", n=4, db=-4, dur=(0.25, 1.1), cen=(500, 4500), about="The head comes off and the bar goes with it.")
def _(r, i):
    t = r.uniform(0.16, 0.24); lead = creak(r, t, 70, 420, BREAKER, 0.1, 0.5, 0.2); f = hits(0.6, [0, 0.0009], [1, -0.5], [0.0001, 0.00012])
    ring = (bar(0.60, 0.019, own("free"), 0.010, 0.026, n=7, most=0.13) + lump(900, 5200, 9, own("fr2"), .012, .08))(f) * 1.5 + again(SOCKET, r)(f) * 0.6 + again(HUB, r)(hits(0.6, 0, 1, 0.0005)) * 1.3 + 0.2 * hp(r.standard_normal(n_(0.6)), 900) * decay(0.6, 0.005, 0.0001)
    ts, am = bounces(r.uniform(0.17, 0.24), 0.07, 0.45, r, 4); tink = again(BOLT[i], r, 0.6)(hits(0.5, ts, am, 0.00006))
    return room(put(0.95, (lead, 0, 0.6), (ring, t, 1), (tink, t, 0.35)), r, 0.12)

@snd("bolt_round", n=5, db=-7, dur=(0.1, 0.55), cen=(900, 6000), about="The socket climbs over the corners.")
def _(r, i):
    k = int(r.integers(2, 4)); ts = np.cumsum(np.r_[0.03, r.uniform(0.010, 0.022, k)]); f = hits(0.4, ts, r.uniform(0.6, 1, k + 1), 0.00016)
    scr = rub(0.10, [0, 1, 1, .5, 0], r, 1200, 7500, 0.6, 260) * 0.09; end = ts[-1] + r.uniform(0.05, 0.09)
    knock = again(WRENCH, r).scale(1, .5, .3)(hits(0.25, [0, 0.006], [1, .4], 0.0003)) + again(HUB, r)(hits(0.25, 0, 1, 0.0009))
    return put(0.42, (again(SOCKET, r)(f) * 0.8 + again(BREAKER, r)(f) * 0.6 + again(HUB, r)(f) * 0.35, 0, 1), (scr, 0.01, 1), (knock, end, 0.7))

@snd("torque_click", n=5, db=-7, dur=(0.03, 0.3), cen=(900, 5500), about="The torque wrench has had enough.")
def _(r, i):
    b = bar(0.42, 0.021, own("torque"), 0.03, n=6) + lump(1500, 5200, 8, own("t2"), 0.02, 0.03, 0.1); f = hits(0.2, [0.001, r.uniform(0.0042, 0.0056)], [1, 0.75], [0.00014, 0.0002])
    return again(b, r, 0.2)(f) + again(HUB, r)(f) * 0.35 + 0.05 * hp(r.standard_normal(n_(0.2)), 2500) * decay(0.2, 0.002, 0.0002)

@snd("bolt_seat", n=4, db=-10, dur=(0.03, 0.3), cen=(300, 3500), about="Runs down and meets its seat.")
def _(r, i): f = hits(0.2, [0.03], [1], 0.0007); return again(HUB, r)(f) + again(IRON, r)(f) * 0.6 + spin(r, 0.2, 6) * ramp(0.2, (0, .6), (0.028, .8), (0.034, 0), (0.2, 0)) * 0.7

# ---------- impact wrench ----------

def vane(s, f, r, loop=False):
    """Air motor: vanes, bearings and a lot of exhaust air."""
    n = n_(s); f = np.broadcast_to(np.asarray(f, float), (n,)); ph = np.cumsum(f) / SR
    if loop: ph *= round(ph[-1]) / ph[-1]
    whine = sum(a * np.sin(TAU * k * ph + p) for k, a, p in ((1, .5, 0), (2, .8, 1), (3, .45, 2), (4, .3, 4), (6, .2, 3), (9, .12, 5))) * (1 + 0.25 * wander(n, r, 60))
    hiss = shape(r.standard_normal(n), lambda q: band(q, 700, 7500) + 0.5 * band(q, 180, 500)); g = np.clip(f / 420, 0, 1.3)
    return (0.10 * whine + 0.30 * hiss) * g
def hammering(n, times, amps, r):
    x = hits(n, times, amps, 0.00013); y = GUN(x) * 1.7 + SOCKET(x) * 1.6 + HUB(hits(n, times, amps, 0.0005)) * 0.7; return y
def blows(s, rate, r, jit=0.06):
    k = int(round(s * rate)); t = (np.arange(k) + r.uniform(-jit, jit, k) + 0.3) * s / k; return t, r.uniform(0.7, 1.0, k)

@snd("impact_loop_free", db=-10, loop=True, dur=(1, 3), cen=(1200, 6000), near=4, far=55)
def _(r, i): return vane(1.6, 430 * (1 + 0.012 * wander(1.6, r, 5)), r, True)
@snd("impact_loop", db=-5, loop=True, dur=(1, 3), cen=(1000, 6000), near=4, far=55, start="impact_start", stop="impact_stop", about="Under load, about 21 blows a second.")
def _(r, i):
    s = 1.6; n = n_(s); t, a = blows(s, 21.25, r); dip = 1 - 0.16 * around(lambda x: lp(x, 40, 1), hits(n, t, a, 0.001) * 700, 2).clip(0, 1)
    return vane(s, 330 * dip, r, True) * 0.8 + around(lambda x: hammering(2 * n, np.r_[t, t + s], np.r_[a, a], r), np.zeros(n), 1)[-n:]
@snd("impact_start", n=3, db=-9, dur=(0.1, 0.5), cen=(900, 6500), near=4, far=55)
def _(r, i): s = 0.26; return put(s, (click(r, GUN, 0.05, 0.0002), 0, 0.25), (vane(s, ramp(s, (0, 60), (0.03, 120), (0.2, 430), (s, 430)), r) * swell(s, 0.05, 0.05), 0.01, 1))
@snd("impact_stop", n=3, db=-10, dur=(0.15, 0.8), cen=(900, 7000), near=4, far=55)
def _(r, i):
    s = 0.5; y = vane(s, ramp(s, (0, 420), (0.1, 260), (0.3, 90), (s, 20)), r) * ramp(s, (0, 0), (.01, 1), (0.2, .5), (s, 0)); return y + 0.12 * hp(r.standard_normal(n_(s)), 2500) * decay(s, 0.05, 0.004) + put(s, (click(r, GUN, 0.05, 0.0002), 0.012, 0.3))
@snd("tool_impact", n=4, db=-5, dur=(0.5, 1.3), cen=(1000, 6000), near=4, far=55, about="One pull of the trigger on a tight bolt.")
def _(r, i):
    s = 0.85; n = n_(s); t0 = 0.13; k = int(r.integers(10, 14)); t = t0 + np.cumsum(r.uniform(0.94, 1.06, k) * np.linspace(0.056, 0.042, k)) - 0.05; t = t[t < 0.66]
    f = ramp(s, (0, 60), (0.03, 130), (0.12, 400), (0.16, 310), (0.66, 380), (0.72, 330), (s, 60)); f = f * (1 - 0.15 * np.clip(lp(hits(n, t, 1, 0.001) * 700, 40, 1), 0, 1))
    return room(put(s, (vane(s, f, r) * swell(s, 0.05, 0.16), 0, 0.75), (hammering(n, t, r.uniform(0.7, 1, len(t)), r), 0, 1)), r, 0.08, tail=0.2)

# ---------- small tools ----------

@snd("tool_screwdriver", n=5, db=-16, dur=(0.25, 0.8), cen=(1200, 6500), about="Three turns of the wrist.")
def _(r, i):
    k = 3; parts = []
    for j in range(k):
        s = r.uniform(0.10, 0.15); parts.append((rub(s, [0, .7, 1, .5, 0], r, 900, 5200, 0.6, 160) + 0.35 * creak(r, s, 120, 190, IRON.scale(1.6), 0.1, 0.5), 0.02 + j * 0.19 + r.uniform(-.01, .01), r.uniform(0.7, 1)))
    return put(0.66, (click(r, SOCKET, 0.04, 0.0001), 0.0, 2.2), *parts)

@snd("tool_pliers", n=5, db=-14, dur=(0.12, 0.6), cen=(1300, 7000))
def _(r, i):
    b = bar(0.18, 0.012, own("plier"), 0.03, n=5) + lump(1900, 7500, 7, own("pl2"), 0.02, 0.03, .1)
    return put(0.42, (again(b, r)(hits(0.1, [0, 0.004], [1, .6], 0.00015)), 0.0, 0.8), (creak(r, 0.16, 60, 120, b, 0.1, 0.5), 0.05, 0.6), (rub(0.12, [0, 1, .4, 0], r, 1800, 6500, .7), 0.07, 0.10), (again(b, r)(hits(0.12, [0, 0.003], [1, .8], 0.00012)), 0.27 + r.uniform(-.02, .02), 1))

@snd("hose_pull", n=5, db=-10, dur=(0.25, 0.9), cen=(250, 2600), pitch=0.07, about="Old rubber on a metal stub: groan, groan, pop.")
def _(r, i):
    s = r.uniform(0.32, 0.5); rub_ = lump(230, 1500, 12, own("hose"), 0.12, 0.02, 0.35); g = creak(r, s, r.uniform(75, 110), r.uniform(190, 280), again(rub_, r), 0.2, 1, 0.12, 0.0008)
    q = 0.16; t = np.arange(n_(q)) / SR; pop = np.sin(TAU * (r.uniform(230, 290) * t + 900 * t ** 2)) * np.exp(-t / 0.018) * np.minimum(1, t / .001) * 0.8 + 0.4 * bp(r.standard_normal(n_(q)), 500, 3500) * decay(q, 0.012, 0.001) * 0.6
    return put(s + 0.24, (g + 0.05 * rub(s, [0, .4, .7, 1], r, 500, 3000, .5, 90), 0, 0.8), (pop, s, 1))

@snd("clip", n=5, db=-13, dur=(0.02, 0.25), cen=(1300, 6500), about="Plastic retaining clip.")
def _(r, i): b = plastic(1100, 6200, 12, own("clip")); f = hits(0.16, [0.001, r.uniform(0.014, 0.026)], [0.55, 1], [0.0002, 0.00011]); return again(b, r)(f) + 0.02 * hp(r.standard_normal(n_(0.16)), 2500) * decay(0.16, 0.012)

@snd("plug_pull", n=5, db=-12, dur=(0.1, 0.55), cen=(450, 3800), about="A spark plug boot or a wiring plug letting go.")
def _(r, i):
    s = r.uniform(0.12, 0.2); b = lump(450, 2300, 10, own("boot"), 0.12, 0.015, 0.2); q = 0.09; t = np.arange(n_(q)) / SR
    pop = np.sin(TAU * (430 * t + 2600 * t * t)) * np.exp(-t / 0.009) * np.minimum(1, t / .0008); return put(s + 0.16, (creak(r, s, 150, 420, b, 0.15, 0.8, 0.26, 0.0004), 0, 0.7), (pop, s, 0.8), (again(plastic(1500, 6000, 9, own("p1")), r)(hits(0.1, [0, .006], [1, .5], 0.00012)), s, 0.7))

@snd("part_off", n=5, db=-11, dur=(0.15, 0.7), cen=(400, 3800), about="A part comes away from what it was stuck to.")
def _(r, i):
    s = 0.14; f = hits(0.4, [0.0, r.uniform(0.02, 0.05)], [1, 0.5], [0.0006, 0.0003]); return put(0.5, (rub(s, [0, .5, 1], r, 500, 3800, 0.7, 140), 0, 0.10), (creak(r, s, 60, 140, IRON, 0.1, 0.4), 0, 0.5), (again(IRON, r)(f) * 0.7 + again(SHEET, r)(f) * 0.35 + again(HUB, r)(f) * 0.4 + again(EDGE, r)(hits(0.4, [0.0, 0.03], [.8, .5], 0.00015)) * .5, s, 1), (rub(0.14, [0, 1, .5, 0], r, 900, 5000, .5), s + 0.03, 0.05))

@snd("part_seat", n=5, db=-9, dur=(0.08, 0.45), cen=(200, 2200), about="Home on its dowels. A dull, final sound.")
def _(r, i):
    f = hits(0.3, [0.0, r.uniform(0.012, 0.022)], [1, 0.35], [0.0011, 0.0007]); return put(0.42, (rub(0.07, [0, .8, 1], r, 700, 3500, .4), 0, 0.06), (again(HUB, r)(f) * 1.5 + again(IRON, r).scale(ring=.5)(f) * 0.6 + again(SLAB, r).scale(1.3)(f) * 0.7 + again(EDGE, r).scale(.8, .4, .5)(hits(0.3, [0.0, 0.014], [1, .5], 0.0002)), 0.07, 1))

def set_down(r, body, w, n_hits, spread, bench, bg, sub=0.0, tail=0.5):
    ts = np.r_[0, np.sort(r.uniform(0.012, spread, n_hits - 1))]; am = np.r_[1, r.uniform(0.2, 0.6, n_hits - 1)]; f = hits(tail, ts, am, np.r_[w, r.uniform(0.4, 0.9, n_hits - 1) * w])
    y = again(body, r)(f) + bg * again(bench, r)(hits(tail, ts, am, w * 1.6)) + 0.55 * again(EDGE, r)(hits(tail, ts, am, 0.00012 + w * 0.12))
    if sub: t = np.arange(n_(tail)) / SR; y += sub * np.sin(TAU * (58 * t + 14 * (1 - np.exp(-t / .03)) * .03 * 20)) * np.exp(-t / 0.055) * np.minimum(1, t / .003)
    return room(y, r, 0.1, tail=0.25)

@snd("part_down", n=5, db=-12, dur=(0.05, 0.5), cen=(500, 4500), about="Light: a cover, a coil, a pump, onto the bench.")
def _(r, i): return set_down(r, SHEET.scale(1.3, .8, .5) + IRON.scale(1.5, .7), 0.0003, 4, 0.07, BENCH, 0.9)
@snd("part_down_medium", n=5, db=-9, dur=(0.1, 0.7), cen=(250, 2600), about="An alternator, a carburetor, a manifold.")
def _(r, i): return set_down(r, IRON.scale(0.8), 0.0008, 3, 0.09, BENCH, 1.5, 0.05)
@snd("part_down_heavy", n=5, db=-5, dur=(0.15, 0.9), cen=(80, 1300), about="A head, a gearbox, on concrete.")
def _(r, i): return set_down(r, IRON.scale(0.5, 1, .8), 0.0022, 3, 0.15, SLAB, 2.4, 0.5, 0.7)
@snd("tool_pick", n=5, db=-17, dur=(0.05, 0.45), cen=(1200, 7500), about="Taking a tool out of the drawer.")
def _(r, i): f = hits(0.25, np.sort(r.uniform(0, 0.09, 4)), r.uniform(0.3, 1, 4), 0.0001); return again(WRENCH, r).scale(1.3, 1, .35)(f) * 0.6 + again(SOCKET, r)(f) * 0.4 + rub(0.25, [0, 1, .3, 0, 0], r, 1500, 6000) * 0.03
@snd("tool_put", n=5, db=-14, dur=(0.08, 0.6), cen=(700, 6000), about="Putting it back on the bench.")
def _(r, i): ts, am = bounces(0, r.uniform(.045, .07), .42, r, 4); f = hits(0.4, ts, am, 0.0002); return again(WRENCH, r).scale(1, 1, .4)(f) * 1.3 + again(BENCH, r)(hits(0.4, ts, am, 0.0006)) * 0.55

@snd("gasket_scrape", n=5, db=-12, dur=(0.2, 0.7), cen=(1500, 7000), pitch=0.06, about="Old gasket off a machined face.")
def _(r, i):
    s = r.uniform(0.28, 0.45); blade = bar(0.11, 0.0016, own("blade"), 0.03, 0.03, n=7) + IRON.scale(1.4, .4)
    return rub(s, [0, .6, 1, .9, .7, 0], r, 1500, 7500, 0.75, 320) * 0.26 + creak(r, s, r.uniform(240, 330), r.uniform(330, 520), again(blade, r), 0.35, 0.6, 0.3, 0.00012) * swell(s, .03, .06) * 0.22

def glug(r, s, rate, lo, hi, loop=False, soft=2600, env=None):
    n = n_(s); y = np.zeros(n + n_(0.4)); k = r.poisson(rate * s); t = r.uniform(0, s, k)
    for q in t: b = bubble(np.exp(r.uniform(np.log(lo), np.log(hi))), r, 0.3); y[int(q * SR):int(q * SR) + len(b)] += b * r.uniform(0.15, 1) ** 2 * (1 if env is None else np.interp(q, np.linspace(0, s, len(env)), env))
    if loop: y[:len(y) - n] += y[n:]
    return (around(lambda x: lp(x, soft), y[:n]) if loop else lp(y, soft))
PAN = panel(0.4, 0.4, 0.002, _r, 0.07, 26, 2200).scale(gain=0.5)

@snd("oil_drain_loop", db=-13, loop=True, dur=(3, 7), cen=(250, 1700), about="A warm, thick stream into a pan.")
def _(r, i): s = 5.0; g = glug(r, s, 85, 2.2, 8.0, True, 2800); st = shape(r.standard_normal(n_(s)), lambda f: band(f, 160, 900)) * (1 + 0.35 * wander(s, r, 3)); return g * 0.5 + around(PAN, g) * 0.25 + 0.22 * st
@snd("oil_drain", n=3, db=-11, dur=(0.5, 1.8), cen=(250, 2000), about="The plug comes out and it starts.")
def _(r, i): s = 1.2; e = [1, 1, .8, .6, .4, .15]; g = glug(r, s, 95, 3, 10, env=e)[:n_(s)]; return g * 0.6 + PAN(hits(s, [0.01, 0.05], [1, .6], 0.002)) * 0.7 + bp(r.standard_normal(n_(s)), 200, 1200) * ramp(s, (0, 0), (0.04, .3), (0.5, .22), (s, 0))
@snd("oil_drip", n=5, db=-17, dur=(0.02, 0.35), cen=(250, 2600))
def _(r, i): b = bubble(r.uniform(3.2, 5.5), r, 0.2); return put(0.28, (PAN(hits(0.2, 0, 1, 0.0006)), 0, 0.5), (b, r.uniform(0.008, 0.02), 0.7))

@snd("hand_cleaner", n=4, db=-15, dur=(0.8, 1.8), cen=(700, 5000), about="Paste, then a rag.")
def _(r, i):
    y = zeros(1.5)
    for j in range(5):
        s = r.uniform(0.17, 0.24); w = rub(s, [0, .8, 1, .6, 0], r, 500 if j < 3 else 900, 2600 if j < 3 else 5200, 0.5, 70) * 0.3
        if j < 3: w = w + lp(grit(s, 420, r, width=0.0002), 3800) * 0.5 * swell(s, .05, .05)
        y += put(1.5, (w, 0.03 + j * 0.26, r.uniform(.7, 1)))
    return y

# ---------- lifting ----------

@snd("jack_pump", n=5, db=-10, dur=(0.35, 1.0), cen=(250, 3200), near=3, about="One stroke of the trolley jack.")
def _(r, i):
    s = 0.62; oil = sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 350, 700 + 2600 * np.clip(t / 0.35, 0, 1))) * ramp(s, (0, 0), (.05, .5), (.33, 1), (.38, 0), (s, 0)) * 0.16
    return put(0.8, (oil, 0.02, 1), (creak(r, 0.34, 34, 62, again(BREAKER, r).scale(.9) + HUB, 0.2, 0.5, .4, .0008), 0.03, 0.45), (again(IRON, r)(hits(0.2, [0, .009], [1, .5], .0004)) + SLAB(hits(.2, 0, 1, .001)), 0.40, 0.9), (again(RATCHET, r)(hits(0.1, 0, 1, .0002)), 0.415, 0.3))
@snd("jack_lower", n=2, db=-11, dur=(0.8, 2.4), cen=(200, 3800), near=3)
def _(r, i):
    s = 1.7; y = sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 900 - 300 * t / s, 4200 - 1500 * t / s)) * ramp(s, (0, 0), (.04, 1), (1.2, .6), (1.4, 0), (s, 0)) * 0.15
    return put(1.9, (click(r, IRON, .1, .0004), 0, 1), (y, 0.03, 1), (creak(r, 1.2, 22, 14, HUB.scale(.8) + BREAKER, .3, .3, .5, .001), 0.1, 0.5), (SLAB(hits(.3, 0, 1, .003)) * 2 + IRON(hits(.3, [0, .02], [1, .4], .001)), 1.40, 0.9))

def motor(s, base, r, parts, hum=0.0, q=0.0):
    """An electric motor: harmonics of its turning, unsteady, never a pure chord. Loops when base * s is whole."""
    n = n_(s); f = round(base * s) / s; fm = 0.004 * wander(n, r, 3); ph = np.cumsum(f * (1 + fm - fm.mean())) / SR; am = 1 + 0.12 * wander(n, r, 9)
    y = sum(a * np.sin(TAU * k * ph + r.uniform(0, 6.28)) for k, a in parts) * am
    if hum: t = np.arange(n) / SR; y += hum * sum(a * np.sin(TAU * 120 * k * t + p) for k, a, p in ((1, 1, 0), (2, .5, 1), (3, .3, 2), (5, .16, 0), (7, .08, 3)))
    return y

@snd("lift_loop", db=-11, loop=True, dur=(2, 6), cen=(120, 2500), near=4, far=45, start="lift_start", stop="lift_stop", about="Two-post lift: motor, screw and the safety pawl.")
def _(r, i):
    s = 4.0; n = n_(s); y = motor(s, 28.75, r, ((1, .3), (2, .7), (4, .4), (7, .3), (12, .22), (24, .10), (36, .06)), 0.35) * 0.5 + 0.35 * shape(r.standard_normal(n), lambda f: band(f, 150, 1500)) * (1 + .3 * wander(n, r, 6))
    t = np.arange(5) * 0.8 + 0.3; c = around(lambda x: (IRON + HUB.scale(1, 1.4))(x), hits(n, np.r_[t, t + .012], np.r_[np.ones(5), np.full(5, .4)], 0.0006)); return y + 2.2 * c + 0.1 * around(lambda x: HUB(x), stickslip(n, 40, r, .5, .0006))
@snd("lift_start", n=2, db=-9, dur=(0.15, 0.8), cen=(100, 2600), near=4, far=45)
def _(r, i): s = .5; return put(s, (IRON(hits(.3, [0, .006], [1, .5], .0004)), 0, .9), (motor(s, 28, r, ((1, .5), (2, .7), (4, .4), (7, .2))) * swell(s, .1, .12), .02, .35))
@snd("lift_stop", n=2, db=-8, dur=(0.2, 1.0), cen=(80, 2200), near=4, far=45)
def _(r, i): return room(put(.7, (IRON(hits(.3, [0, .008], [1, .5], .0004)), 0, .6), (HUB(hits(.5, [0, .06, .1], [1, .5, .2], .0018)) * 2.2 + SLAB(hits(.5, 0, 1, .003)) * 1.5, .12, 1)), r)

CHAIN = lump(1500, 9500, 18, _r, 0.009, 0.05, 0.0, 0.05)
@snd("hoist_loop", db=-12, loop=True, dur=(2, 6), cen=(1200, 7500), near=3.5, far=40, stop="hoist_stop", about="Chain hoist, hand over hand.")
def _(r, i):
    s = 3.6; n = n_(s); t = np.arange(n) / SR; pull = np.clip(np.sin(TAU * t / 1.2), 0, 1) ** 0.6 + 0.08; k = int(26 * s); c = np.cumsum(pull); ts = np.interp(np.linspace(0, c[-1], k, False), c, t)
    x = hits(n, ts, r.uniform(.3, 1, k), .00012) + 0.5 * grit(n, 300, r, pull); pawl = hits(n, ts[::4], .8, .0003); return around(lambda x: CHAIN(x), x) + around(lambda x: IRON(x), pawl) * .7 + .02 * shape(r.standard_normal(n), lambda f: band(f, 1500, 7000)) * pull
@snd("hoist_stop", n=2, db=-12, dur=(0.2, 1.2), cen=(900, 7500), near=3.5, far=40)
def _(r, i): ts = np.sort(r.exponential(.13, 14)); ts = ts[ts < .7]; f = hits(.8, ts, np.exp(-ts / .25), .00015); return CHAIN(f) + IRON(hits(.8, .0, 1, .0005))

# ---------- power tools ----------

HS = Body(SHEET.f[SHEET.f > 700], SHEET.tau[SHEET.f > 700], SHEET.a[SHEET.f > 700])
def grind(s, r, rps, gear, load, loop=True, f=None):
    n = n_(s); f = np.full(n, rps) if f is None else f; ph = np.cumsum(f) / SR
    if loop: ph *= round(ph[-1]) / ph[-1]
    g = np.clip(f / rps, 0, 1); wob = 1 + .18 * wander(n, r, 25)
    tone = sum(a * np.sin(TAU * k * ph + r.uniform(0, 6)) for k, a in ((1, .5), (2, .35), (3, .2), (gear, .55), (gear * 2, .32), (gear * 3, .16), (gear - 1, .2), (gear + 1, .2))) * wob * g
    brush = shape(r.standard_normal(n), lambda q: band(q, 900, 6000)) * (1 + .4 * np.sin(TAU * ph)) * g ** 1.5; y = .16 * tone + .20 * brush
    if load: bite = np.clip(1 + .55 * wander(n, r, 11) + .35 * wander(n, r, 45), .1, 3); y = y * .8 + (.55 * shape(r.standard_normal(n), lambda q: band(q, 2200, 9500)) + .25 * shape(r.standard_normal(n), lambda q: band(q, 500, 2200))) * bite * load + .12 * load * (around(HS, grit(n, 900, r, bite)) if loop else HS(grit(n, 900, r, bite)))
    return y
@snd("grinder_free", db=-10, loop=True, dur=(1.5, 5), cen=(1500, 6500), near=5, far=70, start="grinder_start", stop="grinder_stop")
def _(r, i): return grind(3.0, r, 175, 11, 0)
@snd("grinder_loop", db=-6, loop=True, dur=(1.5, 5), cen=(2500, 7500), near=5, far=70, start="grinder_start", stop="grinder_stop", about="Disc on steel.")
def _(r, i): return grind(3.6, r, 158, 11, 1.0)
@snd("grinder_start", n=2, db=-10, dur=(0.4, 1.2), cen=(1000, 6500), near=5, far=70)
def _(r, i): s = .8; f = 175 * (1 - np.exp(-np.arange(n_(s)) / SR / .16)); return grind(s, r, 175, 11, 0, False, f) * swell(s, .06, .1) + put(s, (click(r, plastic(900, 5000, 9, r), .06, .0003), 0, .5))
@snd("grinder_stop", n=2, db=-12, dur=(1.0, 2.6), cen=(700, 6000), near=5, far=70)
def _(r, i): s = 2.1; f = 175 * np.exp(-np.arange(n_(s)) / SR / .75); return grind(s, r, 175, 11, 0, False, f) * ramp(s, (0, 0), (.015, 1), (1.0, .45), (s, 0))

@snd("sander_free", db=-13, loop=True, dur=(1.5, 5), cen=(700, 5500), near=4, far=45, start="sander_start", stop="sander_stop")
def _(r, i): return grind(3.0, r, 100, 6, 0) * .8 + .1 * shape(r.standard_normal(n_(3.0)), lambda q: band(q, 400, 3000))
@snd("sander_loop", db=-10, loop=True, dur=(1.5, 6), cen=(1500, 6500), near=4, far=45, start="sander_start", stop="sander_stop", about="Paper on filler, back and forth.")
def _(r, i):
    s = 4.0; n = n_(s); t = np.arange(n) / SR; st = .55 + .45 * np.abs(np.sin(np.pi * t * 1.25)); return grind(s, r, 92, 6, 0) * .7 + shape(r.standard_normal(n), lambda q: band(q, 1300, 7500)) * st * (1 + .3 * np.sin(TAU * 92 * t)) * .5
@snd("sander_start", n=2, db=-13, dur=(0.2, 0.8), cen=(500, 5500), near=4, far=45)
def _(r, i): s = .5; f = 100 * (1 - np.exp(-np.arange(n_(s)) / SR / .09)); return grind(s, r, 100, 6, 0, False, f) * swell(s, .03, .1)
@snd("sander_stop", n=2, db=-14, dur=(0.4, 1.4), cen=(400, 5500), near=4, far=45)
def _(r, i): s = 1.0; f = 100 * np.exp(-np.arange(n_(s)) / SR / .3); return grind(s, r, 100, 6, 0, False, f) * ramp(s, (0, 0), (.01, 1), (.5, .4), (s, 0))

def spray(s, r, lo, hi, loop=True): n = n_(s); return shape(r.standard_normal(n), lambda f: band(f, lo, hi) + .25 * band(f, 500, 1500)) * (1 + .12 * wander(n, r, 7) + .06 * wander(n, r, 40))
@snd("spray_loop", db=-13, loop=True, dur=(1.5, 5), cen=(3500, 9500), near=3, far=30, start="spray_start", stop="spray_stop", about="Spray gun, wide fan.")
def _(r, i): return spray(3.2, r, 2600, 11000)
@snd("primer_loop", db=-13, loop=True, dur=(1.5, 5), cen=(2500, 8500), near=3, far=30, start="spray_start", stop="spray_stop", about="Primer: a bigger nozzle, a lower note.")
def _(r, i): return spray(3.2, r, 1700, 8000)
@snd("spray_start", n=3, db=-13, dur=(0.05, 0.4), cen=(2500, 9500), near=3)
def _(r, i): s = .2; return put(s, (click(r, SOCKET, .05, .00015), 0, .4), (spray(s, r, 1900, 11500) * ramp(s, (0, 0), (.012, 1.3), (.05, .9), (s, 0)) * .08, .008, 1))
@snd("spray_stop", n=3, db=-15, dur=(0.05, 0.5), cen=(2000, 9500), near=3)
def _(r, i): s = .28; return put(s, (sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 2200, 10500 - 22000 * t)) * decay(s, .05, .003) * .08, 0, 1), (click(r, SOCKET, .05, .00015), .02, .35))

@snd("washer_loop", db=-9, loop=True, dur=(2, 6), cen=(2000, 7500), near=5, far=60, start="washer_start", stop="washer_stop", about="Pressure washer on a wing.")
def _(r, i):
    s = 4.0; n = n_(s); m = motor(s, 57.5, r, ((1, .8), (2, .6), (3, .5), (6, .25), (9, .12)), .2) * .16; jet = shape(r.standard_normal(n), lambda f: band(f, 2200, 13000)) * (1 + .2 * wander(n, r, 5))
    hit_ = around(HS.scale(.8, .16, .5), grit(n, 2600, r, 1 + .5 * wander(n, r, 3)).clip(-1, 1)) + shape(r.standard_normal(n), lambda f: band(f, 500, 2600)) * .25 * (1 + .35 * wander(n, r, 8)); return m + .5 * jet + .5 * hit_
@snd("washer_start", n=2, db=-10, dur=(0.3, 1.2), cen=(600, 7500), near=5, far=60)
def _(r, i): s = .7; return put(s, (HUB(hits(.3, 0, 1, .001)), 0, .5), (sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 700 + 2200 * np.clip(t / .3, 0, 1), 2600 + 9000 * np.clip(t / .3, 0, 1))) * swell(s, .22, .12) * .3, .03, 1))
@snd("washer_stop", n=2, db=-12, dur=(0.3, 1.2), cen=(300, 5500), near=5, far=60)
def _(r, i): s = .8; return put(s, (HUB(hits(.3, [0, .02], [1, .4], .001)), 0, .8), (sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 500, 9000 * np.exp(-t / .12) + 700)) * decay(s, .12, .004) * .2, 0, 1), (glug(r, .5, 40, 1.5, 4)[:n_(.5)], .15, .12))

@snd("dent_pull", n=4, db=-6, dur=(0.2, 1.1), cen=(200, 3800), near=4, far=45, about="Slide hammer: whizz, clack, and the panel jumps.")
def _(r, i):
    wh = rub(.17, [0, .4, .8, 1], r, 700, 4200, .3) * .05; f = hits(.7, [0, .004], [1, .4], [.0003, .0005]); p = panel(.8, .5, .0022, own("wing"), .035, 60, 3500)
    t = np.arange(n_(.4)) / SR; oil = np.sin(TAU * (95 * t + 240 * (t - .05 * (1 - np.exp(-t / .05))))) * np.exp(-t / .05) * np.minimum(1, t / .004)
    return room(put(.95, (wh, 0, 1), (again(BREAKER, r)(f) * 1.8 + IRON(f) * .9 + EDGE(f) * .5 + again(p, r)(hits(.7, 0, 1, .0012)) * 1.3, .17, 1), (oil, .185, .7)), r, .12)

@snd("welder_loop", db=-9, loop=True, dur=(2, 6), cen=(1200, 6500), near=5, far=50, start="weld_start", stop="weld_stop", about="MIG: the wire shorts out ninety times a second.")
def _(r, i):
    s = 3.6; n = n_(s); t = stickslip(n, 92 * (1 + .25 * wander(n, r, 4)), r, .4, .00008); arc = shape(t, lambda f: band(f, 500, 9000) * 1.0); h = around(lambda x: lp(x, 260, 1), np.abs(t)) * 40; cr = shape(r.standard_normal(n), lambda f: band(f, 900, 8000)) * np.clip(h, 0, 1.6)
    p = .35 * around(lambda x: HUB.scale(2, 1, .3)(x), t) + .7 * grit(n, 26, r, width=.0002, power=1.5); hum = motor(s, 60, r, ((2, 1), (4, .5), (6, .35), (10, .15))) ; return arc * 1.4 + .35 * cr + .7 * p + .014 * hum
@snd("weld_start", n=3, db=-9, dur=(0.05, 0.4), cen=(1200, 7000), near=5, far=50)
def _(r, i): s = .22; return (hp(r.standard_normal(n_(s)), 900) * .3 + 2 * lp(grit(s, 700, r), 8000)) * decay(s, .05, .001) + HUB.scale(2)(hits(s, .003, 1, .0002)) * .8
@snd("weld_stop", n=3, db=-14, dur=(0.1, 0.8), cen=(1500, 8500), near=5, far=50)
def _(r, i): s = .5; return SOCKET(grit(s, 60, r, decay(s, .12))) * .8 + hp(r.standard_normal(n_(s)), 2500) * decay(s, .09, .003) * .03
