"""The auctioneer's chant, with the murmuring voice of voice.py, and what a fist hits. Everything else people say is made in the game, by audio/murmur.gd."""
from synth import *
import voice as V
from scipy.signal import resample_poly

@snd("auction_chant", bus="Voices", group="voices", db=-15, near=7, far=60, loop=True, dur=(6, 10), cen=(250, 1600), about="The auctioneer between two bids: fast, on three notes, a breath now and then. No words.")
def _(r, i):
    v = dict(V.voices()["gus_ferrante"]); v.update(rough=min(v["rough"], .25), bright=.6); d = V.Dice(4711); base = v["pitch"] * 1.32; hz, f1, f2, av, an = [], [], [], [(0., 0.)], [(0., 0.)]; t = .03
    tune = [[0, 0, 0, 3, 0, 0, 3, 5, 3, 0, 0, 3, 0], [0, 0, 3, 0, 0, 3, 0, 5, 5, 3, 0], [3, 3, 0, 0, 3, 0, 0, 0, 3, 5, 3, 3, 0, 0], [0, 3, 0, 0, 3, 0, 5, 3, 0, 0]]
    for notes in tune:
        for j, n in enumerate(notes):
            last = j == len(notes) - 1; q = d.span(.105, .128) * (2.7 if last else 1.22 if j % 4 == 0 else 1); on = q * .93; p = base * 2 ** (n / 12) * d.span(.988, 1.012); lv = (1 if j % 4 == 0 or last else .78) * d.span(.92, 1.05); vo = V.VOWELS[int(d.one() * 5.999)]; lo = V.LOCUS[int(d.one() * 2.999)]; k = (0, 2, 1, 2)[int(d.one() * 3.999)]; h = min((.026, .028, .018)[k], on * .28)
            hz += [(t, p), (t + on * .85, p * (.985 if not last else .97))]; f1 += [(t, 270.), (t + h, 310.), (t + on * .5, float(vo[0])), (t + on, 340.)]; f2 += [(t, float(lo)), (t + h, float(lo)), (t + on * .5, float(vo[1])), (t + on, (vo[1] + 1300) * .5)]
            s = (.35, .0, .6)[k]; av += [(t, 0. if j == 0 else s * lv * .8), (t + h, s * lv), (t + h + .016, lv), (t + on * .75, lv * .9), (t + on, 0. if last else lv * .3)]; an += [(t, .02), (t + h * .7, .10), (t + h + .02, .04), (t + on, .03)]; t += q
        an += [(t + .02, .0), (t + .10, .16), (t + .20, .0)]; t += d.span(.24, .30)      # he breathes in
    sec = t + .02; av.append((sec, 0.)); an.append((sec, 0.)); return resample_poly(V.level(V.sing((hz, f1, f2, av, an), sec, v, "", d)).astype(float), 4, 1)

@snd("punch_air", n=3, bus="Tools", group="people", db=-17, near=2, far=14, dur=(.1, .35), cen=(200, 3000), about="A fist that meets nothing.")
def _(r, i):
    s = .22 + .03 * i; x = noise(s, r, -1) * swell(s, .09, .1); return sweep(x, lambda f, t: band(f, 260 + 900 * np.exp(-((t - .09) / .05) ** 2), 900 + 1500 * np.exp(-((t - .09) / .05) ** 2)))

@snd("punch_hit", n=4, bus="Tools", group="people", db=-9, near=3, far=40, dur=(.2, .8), cen=(100, 2500), about="A fist and a coat, and a spring that has no business being there. From a cartoon, not from a fight.")
def _(r, i):
    s = .55; t = np.arange(n_(s)) / SR; f0 = 150 * r.uniform(.92, 1.1) * (1, 1.12, .9, 1.22)[i]
    thud = np.sin(TAU * np.cumsum(62 + 90 * np.exp(-t / .018)) / SR) * decay(s, .06) + lp(noise(s, r, -1), 900) * decay(s, .018) * .35
    wob = f0 * (1 + .9 * (1 - np.exp(-t / .16))) * (1 + .10 * np.sin(TAU * (17 + 6 * t) * t) * np.exp(-t / .22)); ph = TAU * np.cumsum(wob) / SR
    boing = (np.sin(ph) + .38 * np.sin(2.01 * ph) * np.exp(-t / .12) + .18 * np.sin(3.98 * ph) * np.exp(-t / .06)) * decay(s, .15, .006)
    return thud + boing * .5

@snd("punch_wall", n=3, bus="Tools", group="people", db=-14, near=2, far=18, dur=(.05, .4), cen=(80, 2500), about="Knuckles on something that does not mind.")
def _(r, i):
    s = .22; t = np.arange(n_(s)) / SR; return np.sin(TAU * np.cumsum(95 + 60 * np.exp(-t / .01)) / SR) * decay(s, .03) + lp(noise(s, r, -1), 1800) * decay(s, .009) * .5
