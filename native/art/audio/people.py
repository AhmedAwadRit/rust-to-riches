"""The auctioneer's chant, with the murmuring voice of voice.py. Everything else people say is made in the game, by audio/murmur.gd."""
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
