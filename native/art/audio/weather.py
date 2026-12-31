"""Rain: on the road, on the shop's steel roof, on the car you sit in, off an edge, under tires. Every bed keeps one even level from end to end:
how hard it rains is decided in the game (audio/rain_sounds.gd), not in here."""
from synth import *
from foley_tools import own, again, glug
from foley_shop import GLASS
from ambience import wide, norm, A
_r = own("rain"); W_ = {**A, "group": "weather"}
ROOF = panel(1.20, 0.95, 0.0042, _r, 0.013, 90, 7000, most=.22, tilt=-.55, low=330)    # a sheet between two purlins. The ribs make it act thicker, and its lowest notes hardly leave it
HEADLINER = panel(1.30, 1.12, 0.0050, _r, 0.13, 60, 2200, most=.04, tilt=-.10, low=170)  # a car's roof with felt glued under it

def sheets(s, r, k, density, width, power, spread=1.0):
    """Rain on k sheets side by side, each with its own drops and its own pitch, from left to right."""
    n = n_(s); y = np.zeros((2, n))
    for j in range(k):
        p = spread * (2 * j / (k - 1) - 1); x = norm(around(again(ROOF, r, .6).scale(r.uniform(.86, 1.2)), grit(n, density / k, r, width=width, power=power))); y[0] += x * np.cos((p + 1) * np.pi / 4); y[1] += x * np.sin((p + 1) * np.pi / 4)
    return y / y.std()

@snd("rain_ground", db=-13, about="Asphalt and puddles all around, no drop in front of the others.", **{**W_, "cen": (900, 8000)})
def _(r, i):
    s = 20.0; n = n_(s)
    def one(q): return norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 300) ** -.45 * band(f, 380, 11000)), 1) + .45 * norm(around(lambda x: hp(x, 900), grit(n, 3500, q, width=.00012, power=1.5))) + .30 * norm(glug(q, s, 160, .7, 2.4, True, 7000)[:n])
    return wide(one, r, .25)

@snd("rain_roof", db=-12, side="hall", about="Hard rain on the steel roof, from inside: a wide drumming with the ring of the sheets in it.", **{**W_, "cen": (300, 4000)})
def _(r, i):
    s = 20.0; n = n_(s); low = wide(lambda q: norm(shape(q.standard_normal(n), lambda f: band(f, 110, 520) * np.maximum(f, 60) ** -.3)), r, .4); top = wide(lambda q: norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 300) ** -.4 * band(f, 700, 7500))), r, .15)
    return sheets(s, r, 6, 1500, .00035, 2.2) + .38 * sheets(s, r, 5, 90, .0006, 1.4) + .26 * low + .34 * top

@snd("rain_roof_light", db=-13, side="hall", about="The first drops on the same roof: single taps, each sheet with its own note.", **{**W_, "cen": (300, 4500)})
def _(r, i): s = 20.0; return sheets(s, r, 7, 34, .00024, .9) + .22 * sheets(s, r, 5, 420, .00016, 1.6)

@snd("rain_car", db=-13, about="On the roof and the glass around your head: duller than the shop's roof, felt under the steel.", **{**W_, "cen": (180, 2000)})
def _(r, i):
    s = 20.0; n = n_(s)
    def one(q): return norm(around(again(HEADLINER, q), grit(n, 340, q, width=.0007, power=1.8))) + .40 * norm(around(again(GLASS, q).scale(1.0), grit(n, 210, q, width=.00018, power=2))) + .35 * norm(shape(q.standard_normal(n), lambda f: np.maximum(f, 160) ** -.6 * band(f, 160, 1800)))
    return wide(one, r, .35)

@snd("rain_drip", n=8, bus="Ambience", group="weather", db=-19, dur=(.04, .5), cen=(700, 5000), near=2.5, far=18, pitch=.06, about="One drop from an edge high up into a puddle. The game lets them fall.")
def _(r, i):
    s = .40; f = np.exp(r.uniform(np.log(900), np.log(2300))); t = np.arange(n_(.3)) / SR; tau = r.uniform(.016, .030)
    def plop(f, tau): return np.sin(TAU * f * (t + .9 * t * t)) * np.exp(-t / tau) * np.minimum(1, t / .0012)      # the air it drags down rings, and rises as it comes up
    hit = bp(r.standard_normal(n_(.08)), 1600, 9000) * (decay(.08, .0022, .0002) + .10 * decay(.08, .018, .004)); y = put(s, (hit / np.abs(hit).max(), .001, .25), (plop(f, tau), r.uniform(.007, .020), 1))
    return put(s, (y, 0, 1), (plop(f * r.uniform(1.35, 1.9), tau * .7), r.uniform(.055, .10), .35)) if i % 2 else y

@snd("tire_wet", bus="Engines", group="drive", near=3, far=50, db=-19, loop=True, dur=(3, 7), cen=(1500, 7000), about="Water thrown from four treads at 15 m/s. Lies on top of road_loop.")
def _(r, i): s = 4.0; n = n_(s); return norm(shape(r.standard_normal(n), lambda f: np.maximum(f, 500) ** -.30 * band(f, 650, 9500)) * (1 + .14 * wander(n, r, 11))) + .22 * norm(around(lambda x: hp(x, 1200), grit(n, 700, r, width=.0001, power=2.5)))
