"""Places: rooms by day and night, the harbor, weather, traffic, people. Stereo beds that loop, plus single events the game drops in at random."""
from synth import *
from foley_tools import own, again, SLAB, IRON, CHAIN, TRAY, SHEET, HUB, creak, glug
from foley_shop import SHUT, BELL, buzz
A = dict(bus="Ambience", group="ambience", stereo=True, loop=True, cen=(60, 6000), dur=(12, 45), near=0, far=0)

def wide(fn, r, link=0.35):
    """Two takes that share part of one another: a wide bed that still holds together in mono."""
    a, b, c = fn(r), fn(r), fn(r); k = np.sqrt(link); q = np.sqrt(1 - link); return np.stack([k * c + q * a, k * c + q * b])
def bed(s, lo, hi, tilt=-1.0, breath=.25, hz=.25): return lambda r: shape(r.standard_normal(n_(s)), lambda f: np.maximum(f, 25) ** (tilt / 2) * band(f, lo, hi)) * (1 + breath * wander(n_(s), r, hz)).clip(0)
def norm(x, level=1.0): return x * level / (x.std() + 1e-12)
def at(s, *ev):
    """Events placed on a stereo loop, wrapping at the end. (signal, second, gain, pan -1..1)"""
    n = n_(s); y = np.zeros((2, n))
    for x, t, g, p in ev: idx = (int(t * SR) + np.arange(len(x))) % n; y[0][idx] += x * g * np.cos((p + 1) * np.pi / 4); y[1][idx] += x * g * np.sin((p + 1) * np.pi / 4)
    return y
def far(x, r, cut=1200, wet=1.0, t60=1.1): return unit(room(lp(x, cut), r, wet, t60, 2200, 1.2))

def gull_call(r, n_calls=None, base=None):
    """A herring gull: a hoarse, bending cry with strong harmonics, repeated and falling."""
    k = n_calls or int(r.integers(2, 6)); f0 = base or r.uniform(780, 1000); out = zeros(k * .42 + .7); t0 = 0
    for j in range(k):
        s = r.uniform(.20, .34) * (1.5 if j == 0 and k > 2 else 1); u = np.linspace(0, 1, n_(s)); f = f0 * (1 - .05 * j) * (0.72 + .55 * np.sin(np.pi * u ** .6) ** 1.2) * (1 + .012 * wander(len(u), r, 60)); ph = np.cumsum(f) / SR * TAU
        v = sum(a * np.sin(m * ph + p) for m, a, p in ((1, .55, 0), (2, 1, .4), (3, .85, 1), (4, .5, 2), (5, .35, .3), (6, .2, 1), (7, .1, 2))) * (1 + .5 * np.sin(TAU * r.uniform(55, 80) * u * s) * u) + .25 * bp(r.standard_normal(len(u)), 1800, 5500)
        v = v * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .5 * (1 - .4 * u); out += put(len(out) / SR, (bell(bp(v, 700, 6500), 2600, 1.2, 6), t0, (.95 ** j))); t0 += s + r.uniform(.05, .12)
    return out

@snd("gull", n=6, bus="Ambience", group="ambience", db=-20, dur=(.5, 3.6), cen=(1200, 4200), near=12, far=160, pitch=.05)
def _(r, i): return room(gull_call(r), r, .35, .9, 3000, .9)
def horn(r, f=98, s=3.2):
    t = np.arange(n_(s)) / SR; w = 1 + .003 * wander(len(t), r, 3); ph = np.cumsum(f * w) / SR * TAU; return lp(sum(a * np.sin(k * ph + k) for k, a in ((1, 1), (2, .8), (3, .55), (4, .35), (5, .2), (6, .12))), 700) * swell(s, .35, .7)
@snd("ship_horn", n=2, bus="Ambience", group="ambience", db=-20, dur=(2.5, 6), cen=(80, 600), near=40, far=600, pitch=.0, about="Somewhere past the breakwater.")
def _(r, i): return room(horn(r, (92, 116)[i], 3.4), r, .8, 2.2, 900, 2.0)

def waves(s, r, period=5.5):
    """Small harbor water against stone and hulls: slaps and drains, no surf."""
    n = n_(s); k = max(2, round(s / period * 2)); y = np.zeros(n)
    for j in range(k):
        t0 = (j + r.uniform(-.3, .3)) * s / k; d = r.uniform(1.6, 3.2); w = sweep(r.standard_normal(n_(d)), lambda f, t: band(f, 180, 900 + 2600 * np.exp(-((t - d * .3) / (d * .22)) ** 2))) * swell(d, d * .28, d * .6) * r.uniform(.4, 1); idx = (int(t0 * SR) + np.arange(len(w))) % n; y[idx] += w
    return y + .05 * y.std() * norm(shape(r.standard_normal(n), lambda f: band(f, 200, 2600)), 6) + .06 * glug(r, s, 14, 2.5, 9, True, 1500)[:n]
@snd("harbor", db=-22, about="Water on stone, a halyard on a mast, the port far off. Gulls come from the event list.", **A)
def _(r, i):
    s = 30.0; b = wide(lambda q: norm(waves(s, q), 1), r, .25) + wide(lambda q: norm(bed(s, 30, 260, -1.5)(q), .55), r, .7); ting = CHAIN.scale(.62, 1, 2.5); ev = []
    for t in np.cumsum(r.uniform(.7, 4.5, 14)):
        if t < s: ev.append((far(ting(hits(.5, [0, r.uniform(.05, .2)], [1, .4], .0002)), r, 5000, .35), t, r.uniform(.15, .5), r.uniform(.2, .8)))
    ev += [(far(creak(r, .9, 26, 40, HUB.scale(.7), .4, .5, .4, .001), r, 900, .6), t, .5, -.6) for t in (6.0, 17.5, 24.0)]; return b + 4 * at(s, *ev)

@snd("wind", db=-24, about="Around the corner of a steel building.", **A)
def _(r, i):
    s = 24.0; n = n_(s)
    def one(q):
        g = (1 + .75 * wander(n, q, .16) + .25 * wander(n, q, .9)).clip(.08); low = norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 30) ** -.75 * band(f, 40, 1500)) * g, 1); tt = np.arange(n) / SR
        wh = sweep(np.tile(q.standard_normal(n), 1), lambda f, t: np.exp(-(np.log2(np.maximum(f, 1) / (420 + 260 * np.interp(t, tt, g))) / .22) ** 2)) * g ** 2; return low + .45 * norm(wh, 1)
    return wide(one, r, .45)

@snd("rain_roof", db=-19, about="Rain on a corrugated steel roof, heard from inside.", **{**A, "cen": (400, 6000)})
def _(r, i):
    s = 24.0; n = n_(s); roof = SHUT.scale(.8, 1, .55)
    def one(q): e = (1 + .25 * wander(n, q, .3)).clip(.2); return norm(around(roof, grit(n, 420, q, e, .00025, 3.0)), .8) + norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 200) ** -.35 * band(f, 260, 6500)) * e, .75) + norm(bed(s, 60, 260, -1)(q), .25)
    drip = [(unit(TRAY(hits(.3, 0, 1, .0003)) + 1.2 * put(.3, (bubble(r.uniform(1.6, 3), r, .1), .012, .3))), t, r.uniform(.7, 1.3), .55) for t in np.arange(.4, s, 1.09) + r.uniform(-.06, .06, len(np.arange(.4, s, 1.09)))]; return wide(one, r, .3) + at(s, *drip) * 3.5
@snd("rain_street", db=-19, about="The same rain, outside.", **{**A, "cen": (900, 8000)})
def _(r, i):
    s = 24.0; n = n_(s); return wide(lambda q: norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 300) ** -.45 * band(f, 450, 12000)) * (1 + .15 * wander(n, q, .4)), .9) + .5 * norm(hp(np.tile(grit(n, 900, q, width=.00012), 2), 900)[-n:], 1) + .25 * norm(glug(q, s, 40, .8, 2.6, True, 7000)[:n], 1), r, .25)

def passing(r, s, speed, dist, engine=1.0, cut0=6500):
    """A car going by: tires, engine, distance and Doppler."""
    n = n_(s); t = np.arange(n) / SR - s * .48; d = np.sqrt(dist ** 2 + (speed * t) ** 2); vr = speed ** 2 * t / d; dop = 1 / (1 + vr / 343); src = np.cumsum(dop) / SR; near = dist / d
    tire = sweep(r.standard_normal(n), lambda f, q: band(f, 350 + 250 * np.interp(q, t + s * .48, near), 900 + cut0 * np.interp(q, t + s * .48, near) ** 1.3)); f0 = r.uniform(62, 84); ph = TAU * f0 * src
    eng = sum(a * np.sin(k * ph + p) for k, a, p in ((.5, .35, 0), (1, 1, 1), (1.5, .3, 2), (2, .7, .5), (3, .35, 0), (4, .25, 1), (6, .12, 2))) * (1 + .1 * wander(n, r, 9)); g = near ** 1.25; e = swell(s, s * .2, s * .28); return (tire * .5 + .35 * engine * eng) * g * e, np.clip(speed * t / d, -1, 1)
@snd("car_pass", n=5, bus="Ambience", group="ambience", db=-17, dur=(2.5, 8), cen=(150, 3500), near=10, far=120, pitch=.05, about="One car on the road outside. Doppler is in the recording: play it at the curb.")
def _(r, i): return passing(r, r.uniform(4.2, 6.0), r.uniform(11, 17), r.uniform(5, 8), r.uniform(.6, 1.4))[0]
def cars(s, r, k, dist=(60, 160), cut=700):
    ev = np.zeros((2, n_(s)))
    for j in range(k):
        L = r.uniform(8, 13); x, p = passing(r, L, r.uniform(12, 18), r.uniform(*dist), .8, 500); x = lp(x, cut); i = (int(r.uniform(0, s) * SR) + np.arange(len(x))) % n_(s); d = r.choice([-1, 1]); g = r.uniform(.4, 1) / (x.std() + 1e-9); ev[0][i] += x * g * np.cos((p * d * .8 + 1) * np.pi / 4); ev[1][i] += x * g * np.sin((p * d * .8 + 1) * np.pi / 4)
    return ev
@snd("traffic", db=-26, about="The coast road, three streets away.", **{**A, "cen": (60, 1500)})
def _(r, i): s = 30.0; return wide(lambda q: norm(bed(s, 40, 420, -1.2, .3, .12)(q), 1), r, .5) + .55 * cars(s, r, 6)

@snd("garage_day", db=-24, room=["garage_night", -4], about="The shop with the door up: air, the street, a tin roof warming.", **{**A, "cen": (60, 2500)})
def _(r, i):
    s = 32.0; b = wide(lambda q: norm(bed(s, 35, 300, -1.3, .2, .15)(q), .8) + norm(bed(s, 250, 2400, -1.2, .25, .2)(q), .28), r, .4) + .22 * cars(s, r, 5); ev = [(far(SHUT(hits(.5, [0, r.uniform(.01, .05)], [1, .5], .0004)), r, 3500, .5), t, r.uniform(.12, .35), r.uniform(-.9, .9)) for t in r.uniform(0, s, 7)]
    ev += [(far(IRON.scale(1.3)(hits(.6, [0, .31, .60, .92][:int(r.integers(2, 5))], 1, .0003)), r, 1600, .9, 1.4), t, .16, -.7) for t in (7.3, 21.8)]; return b + 14 * at(s, *ev)
@snd("garage_night", db=-27, side="hall", about="Door down: a deeper room, the roof ticking, one tap that drips.", **{**A, "cen": (50, 2000)})
def _(r, i):
    s = 32.0; n = n_(s); b = wide(lambda q: norm(bed(s, 30, 170, -1.4, .25, .1)(q), .9) + norm(bed(s, 200, 900, -1.4, .35, .12)(q), .18), r, .5) + .05 * buzz(n, r)
    ev = [(far(SHUT(hits(.5, 0, 1, .0005)), r, 2500, .8, 1.6), t, r.uniform(.08, .25), r.uniform(-.9, .9)) for t in r.uniform(0, s, 6)]; ev += [(far(put(.4, (TRAY(hits(.2, 0, 1, .0004)), 0, .4), (bubble(3.1, r, .15), .014, .5)), r, 5000, .5, 1.5), t, .22, .65) for t in np.arange(1.5, s, 4.55)]; return b + 7 * at(s, *ev)
@snd("town_day", db=-24, about="Main street: air, people at work, cars.", **{**A, "cen": (60, 3500)})
def _(r, i): s = 30.0; return wide(lambda q: norm(bed(s, 40, 380, -1.2, .25, .15)(q), .8) + norm(bed(s, 350, 3800, -1.3, .3, .2)(q), .32), r, .35) + .45 * cars(s, r, 6, (18, 60), 2200) + 6 * at(s, *[(far(IRON.scale(.9)(hits(.5, [0, .02], [1, .5], .0004)), r, 1800, .9), t, .14, r.uniform(-1, 1)) for t in r.uniform(0, s, 4)])
@snd("town_night", db=-27, about="Crickets in the weeds by the fence, a transformer, the sea.", **{**A, "cen": (60, 5000)})
def _(r, i):
    s = 28.0; n = n_(s); t = np.arange(n) / SR; out = wide(lambda q: norm(bed(s, 35, 260, -1.4, .3, .1)(q), .8) + norm(waves(s, q, 7), .22), r, .4) + .05 * buzz(n, r)
    for f, rate, p, g, ph in ((4310, 2.0, -.8, .16, 0), (4720, 2.5, .5, .12, .3), (3980, 1.5, .1, .07, .7)): c = np.sin(TAU * f * t + 3 * np.sin(TAU * 7 * t)) * np.clip(np.sin(TAU * 32 * t), 0, 1) ** 2 * (np.mod(t * rate + ph, 1) < .30) * (1 + .4 * wander(n, r, .2)).clip(0); c = around(lambda x: lp(x, 6500), c); out += np.stack([c * np.cos((p + 1) * np.pi / 4), c * np.sin((p + 1) * np.pi / 4)]) * g * 9
    return out

# ---------- people ----------

VOWELS = np.array([[730, 1090, 2440], [530, 1840, 2480], [390, 1990, 2550], [570, 840, 2410], [440, 1020, 2240], [490, 1350, 1690], [660, 1720, 2410]], float)
def babble(s, r, f0, busy=.6, rate=4.4, loop=True):
    """One person talking at the back of a room: a voice source through moving vowels, broken by consonants. No words."""
    n = n_(s); t = np.arange(n) / SR; k = int(s * rate) + 2; edges = np.sort(np.r_[0, r.uniform(0, s, k), s]); v = VOWELS[r.integers(0, len(VOWELS), len(edges))] * (1.12 if f0 > 150 else .97); talk = np.interp(t, np.linspace(0, s, int(s * .8) + 2), (r.uniform(0, 1, int(s * .8) + 2) < busy).astype(float))
    if loop: v[-1] = v[0]; talk = np.where(t > s - .4, talk * (s - t) / .4, talk) * np.clip(t / .3, 0, 1)
    syl = np.abs(np.sin(np.pi * np.interp(t, edges, np.arange(len(edges))))) ** .7; f = f0 * (1 + .16 * wander(n, r, 1.6) + .03 * wander(n, r, 6)); ph = np.cumsum(f) / SR; src = lp(((ph % 1) - .5) * 2, 1800, 1) + .05 * r.standard_normal(n)
    F = [np.interp(t, edges, v[:, j]) for j in range(3)]; tt = t; y = sweep(src, lambda q, u: sum(g / (1 + ((q - np.interp(u, tt, F[j])) / bw) ** 2) for j, (g, bw) in enumerate(((1, 90), (.55, 120), (.25, 170)))), 1024); con = bp(r.standard_normal(n), 2200, 6500) * np.clip(1 - syl * 3.2, 0, 1) * .05; return (y / (y.std() + 1e-9) * syl + con / (con.std() + 1e-9) * .10) * talk
P = dict(bus="Voices", group="people")
@snd("crowd", db=-19, loop=True, stereo=True, dur=(12, 30), cen=(250, 2500), near=0, far=0, about="Thirty people in a cold hall before the next lot.", **P)
def _(r, i):
    s = 20.0; y = np.zeros((2, n_(s)))
    for j in range(30): x = babble(s, r, r.choice([r.uniform(88, 135), r.uniform(165, 225)], p=[.75, .25]), r.uniform(.35, .75), r.uniform(3.6, 5.2)); d = r.uniform(.25, 1); x = around(lambda q: lp(q, 1200 + 3500 * d, 1), x) * d; p = r.uniform(-1, 1); y += np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)])
    m = y / y.std(); h = np.stack([around(lambda q: room(q, np.random.default_rng(5 + c), .8, 1.0, 2400, .8)[:len(q)], m[c]) for c in (0, 1)]); return h + .12 * wide(lambda q: norm(bed(s, 60, 500)(q), 1), r)
@snd("crowd_react", n=3, db=-14, dur=(1.0, 3.2), cen=(250, 2500), near=6, far=60, about="Interest. A bid nobody expected.", **P)
def _(r, i):
    s = 2.0; n = n_(s); u = np.linspace(0, 1, n); y = zeros(s)
    for j in range(16):
        f0 = r.choice([r.uniform(100, 140), r.uniform(180, 240)]); f = f0 * (1 + .22 * np.sin(np.pi * np.clip(u * 1.3 - r.uniform(0, .15), 0, 1))) * (1 + .01 * wander(n, r, 7)); ph = np.cumsum(f) / SR; src = lp(((ph % 1) - .5) * 2, 1500, 1); a = VOWELS[3] * r.uniform(.92, 1.12); y += put(s, (sum(bp(src, q * .92, q * 1.08, 1) * g for q, g in zip(a, (1, .6, .2))) * swell(s, r.uniform(.15, .4), r.uniform(.6, 1.1)), 0, r.uniform(.4, 1)))
    y += .5 * y.std() * sum(babble(s, r, r.uniform(95, 210), .9, 5, False) for _ in range(6)); return room(y, r, .6, .9, 2600, .8)
@snd("cough", n=3, db=-20, dur=(.2, 1.2), cen=(300, 3000), near=4, far=40, about="There is always one.", **P)
def _(r, i):
    def c(g): s = .28; return (lump(420, 2600, 9, r, .10, .02, .2, .3)(r.standard_normal(n_(s)) * decay(s, .055, .006)) * .1 + .5 * lp(((np.cumsum(np.full(n_(s), r.uniform(105, 150)) * ramp(s, (0, 1.3), (s, .7))) / SR) % 1 - .5), 1400) * decay(s, .06, .012)) * g
    return room(put(.8, (c(1), 0, 1), (c(.7), .30, 1)), r, .5, .8, 2600, .7)
