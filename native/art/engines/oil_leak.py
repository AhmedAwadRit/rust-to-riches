"""Fresh oil on an engine, as pictures that play/visible_signs.gd projects onto whatever is there: `run` goes down a wall from the joint it
comes from, `pool` hangs under the lowest edge. Three layers: thick oil that shines, a thin film round it, and dust that stuck to its rim.

  python oil_leak.py <folder> [size]      writes oil_run.png, oil_run_orm.png, oil_run_normal.png and the same for oil_pool

Drawn from formulas only, nothing is downloaded. Numbers are millimeters on a square of 240 mm. Row 0 is the joint."""
import struct, sys, zlib
import numpy as np

SIDE = 240.0


def png(path, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w, n = a.shape
    raw = b''.join(b'\0' + a[y].tobytes() for y in range(h))
    def part(k, d): return struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[n], 0, 0, 0)) + part(b'IDAT', zlib.compress(raw, 9)) + part(b'IEND', b''))


def blur(a, mm, room=0):
    """`room`: pixels to add on every side first, so that nothing comes round from the opposite edge."""
    a = np.pad(a, room, 'edge')
    n = a.shape[0]
    f = np.fft.fftfreq(n, SIDE / (n - 2 * room))
    k = np.exp(-2 * (np.pi * mm) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * k).real[room:n - room, room:n - room]


def noise(rng, n, mm):
    a = blur(rng.standard_normal((n, n)), mm)
    return a / a.std()


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wander(rng, n, mm, along):
    """A line that strays from side to side, one number for every row."""
    k = np.exp(-.5 * (np.arange(-along * 3, along * 3 + 1) / along) ** 2)
    a = np.convolve(rng.standard_normal(n + len(k)), k / np.sqrt((k ** 2).sum()), 'same')[:n]
    return (a - a[0]) * mm


def streaks(rng, n, across, down):
    """Noise pulled long in the direction things run."""
    f = np.fft.fftfreq(n, SIDE / n)
    k = np.exp(-2 * np.pi ** 2 * ((f[:, None] * down) ** 2 + (f[None] * across) ** 2))
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * k).real
    return a / a.std()


def runs(rng, n):
    """How thick the oil lies (0 dry, 1 a full bead) and how much of a wet film there is. A broad ragged curtain with thin trickles in it."""
    y, x = (np.mgrid[0:n, 0:n] + .5) * SIDE / n
    rows = y[:, 0]
    # the curtain: how far down it has come at every place along the joint
    reach = 118 + 46 * wander(rng, n, .42, n // 9) - 46 * wander(rng, n, .42, n // 9)[::-1]
    far = np.zeros(n)
    for a, l, w in ((38, 74, 15), (72, 168, 17), (104, 226, 21), (139, 150, 15), (168, 212, 16), (203, 88, 14)):
        far = np.maximum(far, l * np.exp(-((x[0] - a) / w) ** 4))
    far = .82 * far + .18 * np.clip(reach, 40, 200) * step(18, 50, x[0]) * step(222, 190, x[0])
    down = (far[None] - y) / 34 + .30 * noise(rng, n, 5) + .22 * streaks(rng, n, 1.6, 16) + .10 * noise(rng, n, 1.5)
    film = np.clip(down + .15, 0, 1) * step(6, 26, x + 4 * noise(rng, n, 5)) * step(SIDE - 6, SIDE - 26, x + 4 * noise(rng, n, 5))
    # thick where it seeps out, in a strip along the joint that is never the same height twice
    seep = 6 + 4.0 * wander(rng, n, .5, n // 40)
    thick = .5 * np.sqrt(np.clip(1 - y / np.maximum(seep, 1.2)[None], 0, 1))
    for a, f, w in ((46, 60, 1.3), (69, 158, 2.3), (80, 96, 1.2), (99, 128, 1.5), (108, 224, 2.9), (121, 70, 1.1), (140, 143, 1.7), (163, 205, 2.4), (175, 118, 1.3), (201, 77, 1.5)):
        c = a + wander(rng, n, 2.2, n // 12) + wander(rng, n, .5, n // 60)
        r = w * (1 + .30 * wander(rng, n, .7, n // 26)) * (1 + .7 * np.exp(-rows / 7))
        r = np.maximum(r, w * .4) * step(f + 1, f - 3, rows)
        d = np.abs(x - c[:, None]) / np.maximum(r[:, None], .01)
        ce = c[min(n - 1, int(f / SIDE * n))]
        bead = np.clip(1 - ((x - ce) / (1.35 * w)) ** 2 - ((y - f) / (2.1 * w)) ** 2, 0, 1)
        thick = np.maximum(thick, np.maximum(np.sqrt(np.clip(1 - d ** 2, 0, 1)) * (.42 + .12 * w), np.sqrt(bead) * (.55 + .14 * w)))
    return thick, film


def pool(rng, n):
    y, x = (np.mgrid[0:n, 0:n] + .5) * SIDE / n - SIDE / 2
    e = 1.02 - np.sqrt((x / 96) ** 2 + (y / 46) ** 2) + .20 * noise(rng, n, 11) + .10 * noise(rng, n, 4) + .05 * noise(rng, n, 1.5)
    thick = .34 * np.sqrt(np.clip((e - .34) / .5, 0, 1))
    for a, b, r in ((-37, 5, 5.0), (3, -7, 6.5), (31, 7, 4.6), (58, -3, 3.0), (-56, -5, 3.3), (14, 15, 3.0), (-12, 10, 2.6)):     # drops about to let go
        bead = np.clip(1 - ((x - a) ** 2 + (y - b) ** 2) / r ** 2, 0, 1)
        thick = np.maximum(thick, np.where(bead > 0, .34 + .66 * np.sqrt(bead), 0))
    return thick, np.clip(e / .42, 0, 1) * step(116, 92, np.hypot(x, y))


def write(name, thick, film, rng, to, n):
    soft = noise(rng, n, 1.1)
    grit = noise(rng, n, .45)
    broad = noise(rng, n, 7)
    bead = step(.06, .30, thick)                                       # it stands there, and mirrors
    wet = np.maximum(bead, step(.18, .62, film))                       # a film the light still catches
    near = blur(wet, 2.6, n // 8) * (1 - wet)                                  # just outside the wet
    crust = np.clip(near * 2.8, 0, 1) * step(-1.1, .6, broad + .5 * soft) * (.80 + .18 * grit)
    old = np.clip(blur(wet, 7, n // 8) * 1.5, 0, 1) * (1 - wet) * step(-1.2, .8, broad)     # what earlier leaks left
    a = wet * (.86 + .11 * bead) + (1 - wet) * np.maximum(crust * .80, old * .48)
    oil, film_c, stain, dust = np.array([.050, .034, .020]), np.array([.092, .066, .042]), np.array([.13, .105, .078]), np.array([.40, .345, .275])
    share = np.clip(crust * 1.3 - .08, 0, 1)[..., None]
    c = stain * (1 + .12 * soft)[..., None] * (1 - share) + dust * (1 + .16 * grit + .08 * soft)[..., None] * share
    w = film_c * (1 + .10 * broad + .06 * soft)[..., None] * (1 - bead[..., None]) + oil * bead[..., None]
    c = c * (1 - wet)[..., None] + w * wet[..., None]
    rough = (1 - wet) * (.45 + .10 * soft * (1 - share[..., 0]) + .5 * share[..., 0]) + wet * (bead * .075 + (1 - bead) * (.13 + .035 * np.clip(broad, -1.5, 1.5) + .02 * np.clip(soft, -2, 2)))
    # a bead stands .8 mm proud, the film lies in waves, dust is a rough crust
    high = blur(thick, .6, n // 8) * .8 + wet * .05 * broad + share[..., 0] * .10 * (grit + soft)
    gy, gx = np.gradient(high, SIDE / n)
    nn = np.stack([-gx * 1.4, gy * 1.4, np.ones_like(gx)], -1)         # green up, as Godot wants it; row 0 is the top
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    col, row = np.arange(n)[None].repeat(n, 0), np.arange(n)[:, None].repeat(n, 1)
    edge = np.minimum.reduce([col, n - 1 - col, n - 1 - row] + ([row] if name == 'oil_pool' else [])) * SIDE / n
    a = a * step(0, 8, edge)
    png(f'{to}/{name}.png', np.concatenate([c, a[..., None]], -1))
    png(f'{to}/{name}_orm.png', np.stack([np.ones_like(a), rough, np.zeros_like(a)], -1))
    png(f'{to}/{name}_normal.png', nn * .5 + .5)


if __name__ == '__main__':
    to, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 512
    r = np.random.default_rng(41)
    write('oil_run', *runs(r, n), r, to, n)
    r = np.random.default_rng(12)
    write('oil_pool', *pool(r, n), r, to, n)
