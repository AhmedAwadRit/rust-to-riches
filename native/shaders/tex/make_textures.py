"""Makes the tiling detail textures of the car paint shaders. Original work, no sources needed.
   python make_textures.py [out_dir]      (numpy, scipy and Pillow; always the same result)
Every texture tiles. R is a field with an even histogram (a threshold of 0.3 keeps 30 % of the area), G and B are slopes
(dh/dx and dh/dy, 0.5 is flat), A is a second field. shaders/paint_common.gdshaderinc knows their real size in meters."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
N = 1024


def spectral(n, lo, hi, power, rng):
    """Tiling noise with wavelengths between n/hi and n/lo texels."""
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    r = np.hypot(fx, fy)
    amp = np.where((r >= lo) & (r <= hi), 1.0 / np.maximum(r, 1) ** power, 0)
    z = np.fft.ifft2(np.exp(2j * np.pi * rng.random((n, n))) * amp).real
    return z / z.std()


def even(z):
    order = np.argsort(z, axis=None, kind='stable')
    out = np.empty(z.size)
    out[order] = np.linspace(0, 1, z.size)
    return out.reshape(z.shape)


def slopes(h_m, meters, limit):
    """Height in meters to slopes, squeezed into 0..1 around 0.5. `limit` is the steepest slope that fits."""
    step = meters / h_m.shape[0]
    gx = (np.roll(h_m, -1, 1) - np.roll(h_m, 1, 1)) / (2 * step)
    gy = (np.roll(h_m, -1, 0) - np.roll(h_m, 1, 0)) / (2 * step)
    return np.clip(gx / limit, -1, 1) * 0.5 + 0.5, np.clip(gy / limit, -1, 1) * 0.5 + 0.5


def save(name, *ch):
    a = np.stack([np.clip(c, 0, 1) for c in ch], -1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name), optimize=True)
    print(name, a.shape, 'mean', a.reshape(-1, 4).mean(0).round(3), 'std', a.reshape(-1, 4).std(0).round(3))


def wrap_delta(n, cx, cy):
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    return (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2


def local(n, cx, cy, r):
    """Index grids of a wrapped square around a point, and the distances from it."""
    k = int(np.ceil(r)) + 1
    ix, iy = np.arange(int(cx) - k, int(cx) + k + 1), np.arange(int(cy) - k, int(cy) + k + 1)
    X, Y = np.meshgrid(ix, iy)
    return X % n, Y % n, X - cx, Y - cy


def rust(rng):
    meters = 0.25
    body = spectral(N, 3, 40, 1.5, rng) * 0.6 + spectral(N, 30, 300, 1.2, rng) * 0.35
    pits = np.zeros((N, N))
    for r0, r1, count in ((3, 7, 1500), (6, 15, 420), (14, 34, 60)):     # 0.8 mm to 8 mm across
        for _ in range(count):
            r, cx, cy = rng.uniform(r0, r1), rng.uniform(0, N), rng.uniform(0, N)
            X, Y, dx, dy = local(N, cx, cy, r * 1.5)
            a = rng.uniform(0, np.pi)
            u, v = dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) * rng.uniform(1, 1.6)
            d = np.hypot(u, v) / r + body[Y, X] * 0.16
            pits[Y, X] = np.maximum(pits[Y, X], np.clip(1 - d, 0, 1) ** 0.6 * rng.uniform(0.35, 1))
    scale = spectral(N, 5, 90, 1.3, rng)                                   # flakes that lift in plates
    plates = nd.gaussian_filter(np.floor(scale * 1.6) / 1.6, 0.8, mode='wrap')
    grain = spectral(N, 180, 500, 0.6, rng)
    h = body * 0.5 + plates * 0.55 + grain * 0.10 - pits * 1.9
    sx, sy = slopes(h * 0.00042, meters, 1.6)
    tone = even(spectral(N, 2, 30, 1.0, rng) + spectral(N, 60, 420, 0.7, rng) * 0.55 - pits * 0.7)
    save('rust_detail.png', even(nd.gaussian_filter(h, 0.7, mode='wrap')), sx, sy, tone)


def paint(rng):
    meters = 0.25
    warp = spectral(N, 40, 240, 1.0, rng)
    chips = np.zeros((N, N))
    for r0, r1, count in ((1.6, 4, 420), (3.5, 9, 120), (8, 20, 18)):     # 0.8 mm to 1 cm across
        for _ in range(count):
            r, cx, cy, p = rng.uniform(r0, r1), rng.uniform(0, N), rng.uniform(0, N), rng.random() ** 0.8
            X, Y, dx, dy = local(N, cx, cy, r * 1.7)
            a = rng.uniform(0, np.pi)
            u, v = dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) * rng.uniform(1, 2.0)
            d = np.hypot(u, v) / r + warp[Y, X] * 0.2
            chips[Y, X] = np.maximum(chips[Y, X], p * np.clip((1 - d) * 3.0, 0, 1))
    peel = spectral(N, 24, 75, 0.4, rng) + spectral(N, 60, 130, 0.4, rng) * 0.4  # 3 mm to 10 mm
    sx, sy = slopes(peel * 0.00005, meters, 0.25)
    lines = np.zeros((N, N))
    for _ in range(330):
        a, length = rng.uniform(0, np.pi), rng.uniform(60, 700)
        w, s = rng.uniform(0.45, 0.8), rng.random() ** 2.2 * 0.9 + 0.1
        bend, t = rng.uniform(-0.0007, 0.0007), np.arange(-length / 2, length / 2, 0.5)
        x, y = rng.uniform(0, N) + t * np.cos(a) - bend * t * t * np.sin(a), rng.uniform(0, N) + t * np.sin(a) + bend * t * t * np.cos(a)
        fade = np.minimum(1, (1 - np.abs(t) / (length / 2)) * 4) * s
        ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
        for ox in (-1, 0, 1, 2):
            for oy in (-1, 0, 1, 2):
                dd = np.hypot(ix + ox - x, iy + oy - y)
                np.maximum.at(lines, ((iy + oy) % N, (ix + ox) % N), np.clip(1.25 - dd / w * 0.8, 0, 1) * fade)
    save('paint_detail.png', chips, sx, sy, lines)


def fine(rng):
    meters = 0.12
    h, total = np.zeros((N, N)), np.zeros((N, N))
    prof = np.array([nd.gaussian_filter1d(rng.standard_normal(9000), s) for s in (0.55, 1.0, 2.2)])
    prof /= prof.std(1, keepdims=True)
    deep = np.where(rng.random(9000) > 0.985, -3.0, 0)                      # now and then a grain bites
    prof = prof[0] * 0.75 + prof[1] * 0.6 + prof[2] * 0.25 + nd.gaussian_filter1d(deep, 0.7) * 1.5
    for _ in range(70):                                                    # overlapping passes of a 115 mm disc
        cx, cy, a = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 2 * np.pi)
        dx, dy = wrap_delta(N, cx, cy)
        r = np.hypot(dx + np.cos(a) * 480, dy + np.sin(a) * 480)
        win = np.exp(-((dx / 170) ** 2 + (dy / 170) ** 2) ** 1.5) * rng.uniform(0.25, 1)
        h, total = h + np.interp(r + rng.uniform(0, 7000), np.arange(9000), prof) * win, total + win * win
    h /= np.sqrt(total + 0.02)
    sx, sy = slopes(h * 0.000006, meters, 0.08)
    grain = even(nd.gaussian_filter(rng.standard_normal((N, N)), 0.75, mode='wrap'))
    save('fine_detail.png', even(h), sx, sy, grain)


def beads(rng):
    meters, n = 0.12, 512
    h, prio = np.zeros((n, n)), np.zeros((n, n))
    for r0, r1, count in ((14, 24, 26), (7, 13, 120), (3, 6, 620), (1.5, 2.8, 1500)):  # water drops, 0.7 mm to 1 cm
        for _ in range(count):
            r, cx, cy = rng.uniform(r0, r1), rng.uniform(0, n), rng.uniform(0, n)
            X, Y, dx, dy = local(n, cx, cy, r * 1.35)
            if prio[Y, X].max() > 0 and rng.random() < 0.93:
                continue
            a, sq = rng.uniform(0, np.pi), rng.uniform(1, 1.3)
            d = np.hypot(dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) * sq) / r
            d = d * (1 + 0.05 * np.sin(np.arctan2(dy, dx) * 2 + a * 5) + 0.03 * np.sin(np.arctan2(dy, dx) * 3 + a * 9))
            dome = np.sqrt(np.clip(1 - d * d, 0, 1))
            h[Y, X] = np.maximum(h[Y, X], dome * r * 0.36)
            prio[Y, X] = np.maximum(prio[Y, X], np.where(d < 1, rng.uniform(0.05, 1), 0))
    h = nd.gaussian_filter(h, 0.6, mode='wrap')
    sx, sy = slopes(h * meters / n, meters, 1.2)
    save('water_detail.png', nd.gaussian_filter(prio, 0.5, mode='wrap'), sx, sy, np.clip(h / 6, 0, 1))


for i, make in enumerate((rust, paint, fine, beads)):
    make(np.random.default_rng(1994 + i))
