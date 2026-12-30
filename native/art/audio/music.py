"""The radio: two original tunes, small speaker. And the first of them without the radio, for the title screen.

Written here as chords and notes, played by plucked-string, tine, bar and brush models with human timing. Nothing sampled, nothing borrowed.
"""
from synth import *
from foley_tools import own
from foley_shop import GAV

N = {k: i for i, k in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
def hz(name): p, o = (name[:-1], int(name[-1])); return 440 * 2 ** ((N[p] - 9) / 12 + o - 4)
WOODBOX = Body([98, 196, 285, 410, 620, 940], [.05, .05, .03, .025, .015, .01], [.6, .5, .3, .25, .15, .1]).scale(gain=.05)

def guitar(f, s, r, v=.7, bright=.42): return unit(pluck(f, s, r, bright * (.6 + .5 * v), .991, r.uniform(.13, .22), WOODBOX) * decay(s, s * .6, .001)) * v
def upright(f, s, r, v=.8): x = lp(pluck(f, s, r, .16, .985, .3), 900); return unit(x * decay(s, s * .5, .004) + .15 * hits(s, .001, 1, .002) * 40) * v
def tine(f, s, r, v=.6):
    t = np.arange(n_(s)) / SR; i = 1.5 * v * np.exp(-t / .35) + .12; return (np.sin(TAU * f * t + i * np.sin(TAU * f * t)) + .18 * v * np.sin(TAU * f * 7.03 * t) * np.exp(-t / .05)) * np.exp(-t / (1.1 * (220 / f) ** .4)) * np.minimum(1, t / .003) * (1 + .12 * np.sin(TAU * 4.6 * t)) * np.clip((s - t) / .08, 0, 1) * v
def vibes(f, s, r, v=.5):
    t = np.arange(n_(s)) / SR; return (np.sin(TAU * f * t) * np.exp(-t / .9) + .22 * np.sin(TAU * 3.98 * f * t) * np.exp(-t / .14) + .06 * np.sin(TAU * 9.6 * f * t) * np.exp(-t / .03)) * np.minimum(1, t / .0015) * (1 + .22 * np.sin(TAU * 5.1 * t)) * np.clip((s - t) / .12, 0, 1) * v
def organ(fs, s, r, v=.2):
    t = np.arange(n_(s)) / SR; y = sum(a * np.sin(TAU * f * k * t * (1 + .0006 * np.sin(TAU * 6.1 * t)) + r.uniform(0, 6)) for f in fs for k, a in ((.5, .35), (1, 1), (2, .5), (3, .3), (4, .12))); return lp(y, 2200, 1) * swell(s, .18, .30) * (1 + .18 * np.sin(TAU * 5.8 * t)) * v / len(fs)
def lead(notes, s, r, v=.5):
    """A clean electric guitar with a slide: [(freq, start, length)]. Pitch bends into each note."""
    n = n_(s); f = np.zeros(n); e = np.zeros(n)
    for q, a, d in notes: i, j = n_(a), min(n, n_(a + d)); u = np.arange(j - i) / SR; f[i:] = q; f[i:j] *= 1 - .055 * np.exp(-u / .045); e[i:j] = np.maximum(e[i:j], np.minimum(1, u / .012) * np.exp(-u / (d * .9 + .4)) * np.clip((d - u) / .06, 0, 1))
    f[f == 0] = notes[0][0]; t = np.arange(n) / SR; ph = TAU * np.cumsum(f * (1 + .004 * np.sin(TAU * 5.3 * t))) / SR; y = sum(np.sin(k * ph) * a for k, a in ((1, 1), (2, .45), (3, .28), (4, .12), (5, .08), (7, .03))); return lp(np.tanh(y * 1.1 * e) * .8, 2600, 1) * v
def brush(s, r, v): return sweep(r.standard_normal(n_(s)), lambda f, t: band(f, 1800, 9000)) * swell(s, s * .45, s * .5) * .05 * v
def tap(r, v): return (sweep(r.standard_normal(n_(.16)), lambda f, t: band(f, 900, 8500)) * decay(.16, .035, .002) * .10 + .02 * hits(.16, 0, 1, .002) * 60) * v
def shaker(r, v): return hp(r.standard_normal(n_(.07)), 5200) * swell(.07, .02, .045) * .06 * v

class Tape:
    """A loop in beats. Notes that run past the end come back at the start."""
    def __init__(self, bpm, beats, r, swing=0.0): self.q, self.n, self.r, self.sw = 60 / bpm, n_(beats * 60 / bpm), r, swing; self.y = np.zeros((2, self.n))
    def add(self, x, beat, g=1.0, pan=0.0, loose=.012):
        b = np.floor(beat); f = beat - b; f = f + self.sw * (1 - abs(2 * f - 1)) if f else f; i = (n_((b + f) * self.q) - 1 + int(self.r.normal(0, loose) * SR) + np.arange(len(x))) % self.n; np.add.at(self.y[0], i, x * g * np.cos((pan + 1) * np.pi / 4)); np.add.at(self.y[1], i, x * g * np.sin((pan + 1) * np.pi / 4))

A_CH = [("G2", "G3 B3 D4 G4"), ("G2", "Gb3 B3 D4 A4"), ("E2", "G3 B3 D4 E4"), ("D2", "Gb3 B3 D4 G4"), ("C3", "G3 C4 E4 B4"), ("C3", "G3 C4 E4 G4"), ("D3", "A3 C4 Gb4 A4"), ("D3", "A3 C4 E4 Gb4"),
        ("G2", "G3 B3 D4 G4"), ("B2", "Gb3 A3 D4 Gb4"), ("C3", "G3 C4 E4 G4"), ("A2", "G3 C4 E4 A4"), ("E2", "G3 B3 E4 G4"), ("A2", "G3 C4 E4 G4"), ("D3", "G3 C4 D4 A4"), ("D3", "Gb3 C4 D4 A4")]
A_TUNE = [(8.5, "B4", .9), (9.5, "D5", .5), (10, "E5", 1.8), (13, "D5", .8), (14, "B4", 1.7), (16.5, "G4", .9), (17.5, "A4", .5), (18, "B4", 2.2), (24.5, "A4", .9), (25.5, "Gb4", .5), (26, "E4", 1.0), (27, "Gb4", 2.6),
          (32.5, "D5", .9), (33.5, "B4", .5), (34, "G4", 1.6), (36.5, "Gb4", .9), (37.5, "A4", .5), (38, "D5", 1.8), (40.5, "E5", .9), (41.5, "D5", .5), (42, "B4", .9), (43, "G4", 1.6), (46, "A4", 1.8), (48.5, "B4", .9), (49.5, "G4", .5), (50, "E4", 1.8), (54, "G4", 1.6), (57, "A4", 1.3), (58.5, "G4", .4), (59, "D4", 3.2)]
def breakwater(r, title=False):
    """Breakwater. 74 to the minute, G. A guitar, a bass, brushes, an organ in the next room."""
    T = Tape(74, 64, r); q = T.q; g = {}
    for b, (bass, ch) in enumerate(A_CH):
        c = ch.split(); pat = [(0, 0), (.5, 1), (1, 2), (1.5, 3), (2, 2), (2.5, 1), (3, 3), (3.5, 2)] if b % 2 == 0 else [(0, 0), (.5, 2), (1, 3), (1.5, 1), (2, 2), (3, 3), (3.5, 1)]
        for bt, k in pat: T.add(guitar(hz(c[k]), 2.6, r, r.uniform(.45, .8) * (1.15 if bt == 0 else 1)), b * 4 + bt, .30, -.35)
        T.add(upright(hz(bass), 1.7, r, .9), b * 4, .55); T.add(upright(hz(bass) * (1.5 if b % 2 else 1), 1.2, r, .7), b * 4 + 2.5 - (b % 2) * .5, .45)
        T.add(organ([hz(x) for x in c[1:]], 4 * q + .3, r), b * 4, .55 if title else .40, .4)
        if not title:
            for bt in range(4): T.add(brush(q * .95, r, .9), b * 4 + bt, .8, .15); (bt % 2) and T.add(tap(r, r.uniform(.7, 1)), b * 4 + bt, 1.0, .15)
    for bt, note, d in A_TUNE: T.add(lead([(hz(note), 0, d * q)], d * q + .1, r, .55), bt, .42 if not title else .34, .22, .018)
    return T.y

B_CH = [("D2", "F3 A3 C4 E4"), ("D2", "F3 A3 C4 E4"), ("G2", "F3 A3 B3 E4"), ("G2", "F3 A3 B3 D4"), ("C2", "E3 G3 B3 D4"), ("C2", "E3 G3 A3 D4"), ("A2", "G3 Bb3 Db4 E4"), ("A2", "G3 Bb3 Db4 F4"),
        ("D2", "F3 A3 C4 E4"), ("G2", "F3 A3 B3 E4"), ("E2", "G3 Bb3 D4 F4"), ("A2", "G3 Bb3 Db4 E4"), ("Bb2", "A3 D4 F4 A4"), ("G2", "F3 Bb3 D4 F4"), ("A2", "G3 Bb3 D4 E4"), ("A2", "G3 Bb3 Db4 E4")]
B_TUNE = [(1.5, "A4", .5), (2, "D5", 1), (3, "E5", .5), (3.5, "F5", 1.6), (6.5, "E5", .5), (7, "D5", .9), (8.5, "B4", 2.4), (13.5, "A4", .5), (14, "B4", .5), (14.5, "D5", 1), (16, "E5", 2.6), (20.5, "D5", .5), (21, "B4", .8), (22, "G4", 1.6), (25.5, "Bb4", .5), (26, "Db5", .8), (27, "E5", 1.7), (30, "F5", .5), (30.5, "E5", 1.2),
          (33.5, "F5", .5), (34, "E5", .5), (34.5, "D5", 1.4), (37, "E5", .5), (37.5, "B4", 1.8), (41.5, "D5", .5), (42, "F5", 1), (43, "G5", .8), (44, "E5", 2), (48.5, "D5", .5), (49, "F5", .9), (50, "A5", 1.7), (53, "F5", .5), (53.5, "D5", 1.6), (57, "E5", .5), (57.5, "D5", .5), (58, "Bb4", .9), (59, "A4", 2.6)]
def last_bus(r):
    """Last Bus. 96 to the minute, D minor. Electric piano, vibraphone, a shaker and somebody's foot."""
    T = Tape(96, 64, r, .03); q = T.q
    for b, (bass, ch) in enumerate(B_CH):
        c = [hz(x) for x in ch.split()]
        for bt, d, v in ((0, 1.3, .6), (1.5, .5, .5), (2.5, 1.2, .55)) if b % 2 == 0 else ((.5, .9, .5), (2, .5, .55), (3, .8, .45)): [T.add(tine(f, d * q + .15, r, v * r.uniform(.8, 1.05)), b * 4 + bt, .20, -.25, .006) for f in c]
        f = hz(bass); [T.add(upright(f * k, .95, r, v), b * 4 + bt, .55) for bt, k, v in ((0, 1, .9), (1.5, 1.5, .7), (2, 1.5, .8), (3.5, 1, .65))]
        for e in range(8): T.add(shaker(r, (1, .55, .8, .6)[e % 4] * r.uniform(.85, 1.1)), b * 4 + e / 2, .9, .45, .005)
        for bt in ((1, 2.5) if b % 2 else (0, 1.5, 3)): T.add(GAV.scale(1.3)(hits(.12, 0, 1, .0003)), b * 4 + bt, .10, .1, .006)
    for bt, note, d in B_TUNE: T.add(vibes(hz(note), max(1.0, d * q + .5), r, .6), bt, .34, .3, .014)
    return T.y

def small_speaker(y, r):
    """A paper cone the size of a hand, a tired amplifier, a station not quite on the dot."""
    m = y.mean(0); m = m / (m.std() + 1e-9) * .22; n = len(m); x = around(lambda v: bell(bell(bp(v, 190, 4600), 420, 1.2, 4), 1900, 1.4, 4), m); x = np.tanh(1.7 * x + .06) - np.tanh(.06); return x + .010 * shape(r.standard_normal(n), lambda f: band(f, 500, 4000)) * (1 + .4 * wander(n, r, .5))
R = dict(bus="Music", group="music", loop=True)
@snd("radio_1", db=-12, dur=(48, 56), cen=(250, 2500), near=2.2, far=22, about="Breakwater, on the shop radio.", **R)
def _(r, i): return small_speaker(breakwater(r), r)
@snd("radio_2", db=-12, dur=(38, 44), cen=(250, 2800), near=2.2, far=22, about="Last Bus, on the shop radio.", **R)
def _(r, i): return small_speaker(last_bus(r), r)
@snd("title_theme", db=-16, dur=(48, 56), cen=(150, 2500), near=0, far=0, stereo=True, about="Breakwater without the radio and the drums.", **R)
def _(r, i):
    y = breakwater(r, True); h = np.stack([around(lambda v: room(v, np.random.default_rng(70 + c), .35, 1.8, 3000, 1.6)[:len(v)], y[c]) for c in (0, 1)]); return np.stack([around(lambda v: hp(v, 45), h[c]) for c in (0, 1)])
