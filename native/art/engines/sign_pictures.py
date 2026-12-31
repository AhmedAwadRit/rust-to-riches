"""What is worn, torn, wet or rotten on a car, as pictures that play/visible_signs.gd projects onto it:

  sign_tear        a seam of a seat that has come open: foam, curled edges, threads        160 x 80 mm
  sign_split       vinyl that has cracked and pulled apart, away from the seam             160 x 80 mm
  sign_pedal       the pad of a pedal, trodden smooth, steel at one corner                 the whole pad
  sign_damp        wet carpet with the mark the water left at its edge                     480 x 480 mm
  sign_rotor       a brake rotor with grooves and a lip                                    the whole rotor, from the hub to the edge
  sign_rot         a chassis rail rusted through                                           220 x 110 mm

  python sign_pictures.py <folder> [size]      writes each as .png, _orm.png and _normal.png

Drawn from formulas only, nothing is downloaded. The tools are those of oil_leak.py; lengths are millimeters."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oil_leak as L
from oil_leak import png, blur, noise, step, wander, streaks


def rgb(*c): return np.array(c, float)
def on(c, k): return c * np.asarray(k)[..., None]
def over(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]


def write(to, name, c, a, rough, metal, high, n, keep=None, tilt=1.0):
    """`high` is the relief in millimeters. `keep`: the rows that are saved, for pictures wider than high."""
    gy, gx = np.gradient(high, L.SIDE / n)
    nn = np.stack([-gx * tilt, gy * tilt, np.ones_like(gx)], -1)       # green up; row 0 is the top
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    s = slice(None) if keep is None else slice(*keep)
    half = lambda x: (x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]) / 4
    a = np.clip(a, 0, 1)
    a[:, [0, -1]] = 0
    a[[s.start or 0, (s.stop or n) - 1]] = 0
    png(f'{to}/{name}.png', np.concatenate([c, a[..., None]], -1)[s])
    png(f'{to}/{name}_orm.png', half(np.stack([np.ones_like(a), np.broadcast_to(rough, a.shape), np.broadcast_to(metal, a.shape)], -1)[s]))
    png(f'{to}/{name}_normal.png', half((nn * .5 + .5)[s]))


def foam(rng, n, inside, deep):
    """Old seat foam: yellow, matte, full of small holes, brown where air and light have been at it longest."""
    pore = noise(rng, n, .55) + .6 * noise(rng, n, 1.1)
    lump = noise(rng, n, 4)
    c = over(np.broadcast_to(rgb(.70, .55, .27), (n, n, 3)), np.broadcast_to(rgb(.52, .34, .12), (n, n, 3)), np.clip(.35 + .3 * lump, 0, 1))
    c = on(c, 1 + .10 * pore) * (1 - .62 * step(.75, 1.9, -pore))[..., None]
    return on(c, 1 - .80 * deep), .35 * pore + .9 * lump


def tear(rng, n, to):
    L.SIDE = 160.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * L.SIDE / n - L.SIDE / 2
    row = np.arange(n)
    mid = wander(rng, n, 1.1, n // 9); mid -= mid[n // 2]              # a seam is nearly straight
    ends = (-61, 57)
    t = np.clip((x[0] - ends[0]) / (ends[1] - ends[0]), 0, 1)
    wide = 12.5 * np.sin(np.pi * t ** .86) ** .72
    upper = wide * (.62 + .13 * wander(rng, n, .8, n // 40)) ; lower = wide * (.50 + .13 * wander(rng, n, .8, n // 36))
    v = y - mid[None]
    fray = .55 * noise(rng, n, .5) + .5 * noise(rng, n, 1.6)
    d = np.where(v < 0, upper[None] + v, lower[None] - v) + fray * step(0, 4, wide)[None]    # > 0 inside, in millimeters from the edge
    inside = step(-.35, .35, d) * (wide > .4)[None]
    deep = np.clip(1 - d / np.where(v < 0, 5.5, 3.0), 0, 1) ** 1.6 * inside      # the lip above throws the longer shadow
    fc, fh = foam(rng, n, inside, deep)
    lip = np.exp(-(np.clip(-d, 0, None) / 2.6) ** 2) * (1 - inside) * step(.4, 3, wide)[None]
    pull = np.clip(1 + d / 17, 0, 1) * (1 - inside) * step(1, 7, wide)[None]      # the cloth round it is pulled in folds
    fold = streaks(rng, n, 2.2, 13) * pull
    edge = np.broadcast_to(rgb(.040, .034, .030), (n, n, 3)) * (1 + .22 * noise(rng, n, .6))[..., None]
    c = over(edge, fc, inside)
    a = np.maximum(inside, np.maximum(lip * .97, np.clip(.30 * pull * step(.1, 1.3, -fold), 0, .4)))
    high = -5.0 * inside * np.clip(d / 3.5, 0, 1) ** .5 + fh * inside * .5 + 2.6 * lip + fold * .7
    # threads that still hold, or hang
    for k in range(13):
        x0 = rng.uniform(ends[0] + 14, ends[1] - 14); i = int((x0 + 80) / 160 * n); w = wide[i]
        lean = rng.uniform(-.5, .5); far = rng.choice([1.0, .55, .4]); up = rng.random() < .5
        y0, y1 = (mid[i] - upper[i], mid[i] - upper[i] + far * (upper[i] + lower[i])) if up else (mid[i] + lower[i], mid[i] + lower[i] - far * (upper[i] + lower[i]))
        s = np.clip((y - y0) / (y1 - y0 + 1e-6), 0, 1)
        q = np.hypot(x - (x0 + lean * w * s + 1.2 * np.sin(s * 5 + k)), y - (y0 + s * (y1 - y0)))
        m = step(.55, .22, q)
        c = over(c, np.broadcast_to(rgb(.44, .41, .36), (n, n, 3)), m); a = np.maximum(a, m * .95); high = high + m * .8
    # where the seam still holds it shows its needle holes, stretched
    for x0 in list(range(-76, ends[0] + 4, 5)) + list(range(ends[1] - 2, 78, 5)):
        i = int((x0 + 80) / 160 * n)
        m = step(1.5, .7, np.hypot((x - x0) / 1.7, y - mid[i])) * .85
        c = over(c, np.broadcast_to(rgb(.02, .018, .016), (n, n, 3)), m); a = np.maximum(a, m); high = high - m
    write(to, 'sign_tear', c, a, .93, 0.0, high, n, (n // 4, n * 3 // 4), .9)


def split(rng, n, to):
    """Vinyl does not fray. It cracks, the crack runs on, and the skin shrinks away from it and turns up."""
    L.SIDE = 160.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * L.SIDE / n - L.SIDE / 2
    d = np.full((n, n), -99.0)
    def cut(p, q, w):
        nonlocal d
        p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); l = np.linalg.norm(q - p)
        s = (x - p[0]) * u[0] + (y - p[1]) * u[1]; t = np.clip(s / l, 0, 1)
        bend = 2.2 * np.sin(t * 5.1 + p[0]) + .9 * np.sin(t * 13 + p[1])
        off = np.abs(-(x - p[0]) * u[1] + (y - p[1]) * u[0] - bend) + np.maximum(0, np.maximum(-s, s - l))
        d = np.maximum(d, w * (1 - t) ** .55 * (.75 + .25 * np.sin(t * 9 + w)) - off)
    cut((0, 0), (-56, 7), 6.0); cut((0, 0), (52, -9), 6.6); cut((3, 0), (17, 27), 4.6); cut((-24, 3), (-37, -17), 2.4); cut((27, -4), (43, 12), 2.2)
    d += .35 * noise(rng, n, 2.2)
    inside = step(-.25, .25, d)
    deep = np.clip(1 - d / 2.6, 0, 1) ** 1.4 * inside
    fc, fh = foam(rng, n, inside, deep)
    lip = np.exp(-(np.clip(-d, 0, None) / 1.9) ** 2) * (1 - inside)
    near = np.clip(1 + d / 15, 0, 1) * (1 - inside)
    web = np.abs(noise(rng, n, 3.2)); fine = step(.10, .02, web) * near ** 1.5      # fine cracks round it
    c = over(np.broadcast_to(rgb(.045, .038, .032), (n, n, 3)), fc, inside)
    a = np.maximum(inside, np.maximum(lip * .92, fine * .75))
    write(to, 'sign_split', c, a, .88 * inside + .5 * (1 - inside), 0.0, -3.5 * inside * np.clip(d / 2.5, 0, 1) ** .5 + fh * inside * .4 + 2.4 * lip - fine * .6, n, (n // 4, n * 3 // 4), .9)


def pedal(rng, n, to):
    L.SIDE = 80.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * L.SIDE / n - L.SIDE / 2
    e = (np.abs(x / 35) ** 2.6 + np.abs(y / 33) ** 2.6) ** (1 / 2.6) + .035 * noise(rng, n, 5)
    worn = step(1.04, .74, e)                                           # deepest where the ball of the foot lands
    corner = (x - 21) * .72 + (y - 21) * .70 + 1.3 * noise(rng, n, 3) + .5 * noise(rng, n, .8)
    steel = step(-.4, .5, corner)
    rim = np.exp(-(np.clip(-corner, 0, None) / 1.5) ** 2) * (1 - steel)
    scratch = streaks(rng, n, .35, 7)
    broad = noise(rng, n, 8)
    c = over(np.broadcast_to(rgb(.118, .116, .114), (n, n, 3)) * (1 + .10 * broad + .07 * scratch)[..., None], np.broadcast_to(rgb(.02, .02, .02), (n, n, 3)), rim)
    c = over(c, np.broadcast_to(rgb(.70, .69, .66), (n, n, 3)) * (1 + .10 * scratch + .05 * broad)[..., None], steel)
    rough = (1 - steel) * (.17 + .03 * np.clip(broad, -1.5, 1.5) + .02 * np.clip(scratch, -2, 2) + .35 * rim) + steel * (.30 + .06 * np.clip(scratch, -1.5, 2))
    write(to, 'sign_pedal', c, np.maximum(worn * .96, np.maximum(steel, rim * .9)), rough, steel * .45, -.9 * steel - .7 * worn - .4 * rim + .012 * scratch, n)


def damp(rng, n, to):
    L.SIDE = 480.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * L.SIDE / n - L.SIDE / 2
    r = np.hypot(x / 1.0, (y + 10) / 1.02)
    d = 172 - r + 21 * noise(rng, n, 34) + 9 * noise(rng, n, 13) + 1.6 * noise(rng, n, 4)      # > 0 inside, millimeters from the edge
    pile = noise(rng, n, 1.05); tuft = noise(rng, n, 3.0)
    wet = step(-6, 16, d - 9)
    soaked = step(22, 75, d + 10 * tuft)
    tide = np.exp(-((d - 1.5) / 7.5) ** 2) * np.clip(.86 + .22 * tuft, 0, 1)
    older = np.exp(-((d + 15 + 5 * noise(rng, n, 22)) / 3.2) ** 2) * .40 * step(-.3, .8, noise(rng, n, 26))     # it was bigger once
    c = over(np.broadcast_to(rgb(.024, .021, .018), (n, n, 3)) * (1 + .45 * pile)[..., None], np.broadcast_to(rgb(.37, .325, .245), (n, n, 3)) * (1 + .20 * pile)[..., None], np.clip(tide * 1.2 + older, 0, 1))
    a = np.maximum(wet * (.60 + .24 * soaked), np.maximum(tide * .56, older * .8))
    rough = 1 - wet * (.55 + .36 * soaked * step(-1.2, .8, pile))                              # the tips of the pile shine
    write(to, 'sign_damp', c, a, rough, 0.0, .9 * pile + .25 * tuft, n, None, .45)


def rotor(rng, n, to):
    """The rotor fills the picture. The pads run from .60 to .925 of its radius; outside that a lip of the old thickness has stayed, and rusted."""
    L.SIDE = 2.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * 2 / n - 1
    r = np.hypot(x, y); w = np.arctan2(y, x)
    k = 4096; line = np.zeros(k); at = np.linspace(0, 1, k)
    for i in range(19):                                                  # deep ones, never evenly spaced
        c = rng.uniform(.615, .915); b = rng.uniform(.0035, .0085); line -= rng.uniform(.35, 1.0) * np.clip(1 - np.abs(at - c) / b, 0, 1) ** .7
    line = np.maximum(line, -1.15)
    fine = np.convolve(rng.standard_normal(k), np.ones(5) / 5, 'same') * .30
    g = np.interp(r, at, line); f = np.interp(r, at, fine)
    swept = step(.592, .606, r) * step(.932, .922, r)
    lip = step(.922, .932, r) * step(1.0, .985, r)
    inner = step(.53, .56, r) * step(.606, .592, r)
    blot = noise(rng, n, .045); spot = noise(rng, n, .012)
    steel = np.broadcast_to(rgb(.60, .59, .575), (n, n, 3)) * (1 + .16 * f + .04 * blot)[..., None]
    c = over(steel, np.broadcast_to(rgb(.060, .054, .050), (n, n, 3)), np.clip(-g * 1.15, 0, 1) ** .8)
    c = c * (1 - .28 * step(.6, .95, np.interp(r, at, np.convolve(np.abs(line), np.ones(161) / 161, 'same')) * 3))[..., None]
    rust = np.broadcast_to(rgb(.33, .155, .065), (n, n, 3)) * (1 + .20 * blot + .18 * spot)[..., None]
    c = over(c, rust, np.clip(lip + inner, 0, 1))
    c = over(c, np.broadcast_to(rgb(.03, .022, .018), (n, n, 3)), np.exp(-((r - .928) / .006) ** 2) * .8)      # the step at the lip
    high = swept * g * .030 + lip * .05 + (lip + inner) * .004 * spot
    write(to, 'sign_rotor', c, np.clip(swept + lip + inner * .8, 0, 1), swept * (.30 + .10 * np.clip(-g, 0, 1) + .03 * f) + (1 - swept) * .92, swept * (.80 - .5 * np.clip(-g, 0, 1)), high, n, None, .9)


def rot(rng, n, to):
    L.SIDE = 220.0
    y, x = (np.mgrid[0:n, 0:n] + .5) * L.SIDE / n - L.SIDE / 2
    big, mid, fine = noise(rng, n, 13), noise(rng, n, 4.2), noise(rng, n, 1.3); grit = noise(rng, n, .6)
    d = 1 - np.sqrt((x / 47) ** 2 + ((y + 2) / 15) ** 2)
    d = d * 17 + 4.2 * big + 3.0 * mid + 1.3 * fine                      # > 0 in the hole, about millimeters from its edge
    d2 = (1 - np.sqrt(((x - 66) / 12) ** 2 + ((y - 7) / 7) ** 2)) * 8 + 1.8 * mid + 1.0 * fine                 # and a small one beside it
    d = np.maximum(d, d2)
    hole = step(-.4, .5, d)
    thin = np.clip(1 + d / 9, 0, 1) * (1 - hole)                         # paper-thin metal round the hole
    f = np.sqrt((x / 98) ** 2 + (y / 45) ** 2)
    rusty = step(1.02, .66, f + .13 * mid + .10 * big + .04 * fine)
    flake = step(-.1, .25, mid + .5 * fine) * rusty                      # layers that lift
    lay = blur(flake, .7, 64)
    c = over(np.broadcast_to(rgb(.30, .125, .045), (n, n, 3)), np.broadcast_to(rgb(.155, .064, .032), (n, n, 3)), np.clip(.5 + .45 * big + .2 * fine, 0, 1))
    c = over(c, np.broadcast_to(rgb(.52, .245, .075), (n, n, 3)), np.clip(.55 * step(.4, 1.7, fine + .6 * mid) + .35 * thin, 0, .85))
    c = on(c, 1 + .16 * grit) * (1 - .55 * np.clip(np.abs(lay - .5) < .28, 0, 1) * rusty)[..., None]
    c = over(c, np.broadcast_to(rgb(.004, .003, .003), (n, n, 3)), hole)
    c = over(c, np.broadcast_to(rgb(.09, .038, .018), (n, n, 3)), np.exp(-((d - 1.7) / 1.3) ** 2) * .8 * hole)   # the far edge, seen through it
    high = 1.1 * lay + .25 * grit * rusty + .5 * mid * rusty + 2.2 * thin ** 2 - 6 * hole
    write(to, 'sign_rot', c, np.maximum(rusty * .97, hole), 1.0, 0.0, high, n, (n // 4, n * 3 // 4), .8)


if __name__ == '__main__':
    to, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 512
    for i, f in enumerate((tear, split, pedal, damp, rotor, rot)):
        f(np.random.default_rng(70 + i), n // 2 if f is pedal else n, to)
