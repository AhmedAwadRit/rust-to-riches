"""DSP building blocks for the game's sounds: struck bodies (modal banks), contact forces, friction, bubbles, rooms, loops, levels.

Everything is deterministic: pass a numpy Generator. Times in seconds, frequencies in Hz, sizes in meters.
A sound is made the way it is made in the workshop: a force (impact, scrape, stick-slip) drives a body (bar, panel, pipe, wood, air).
"""
import numpy as np
from scipy import signal as sg

SR = 44100
TAU = 2 * np.pi

def n_(s): return max(1, int(round(s * SR)))
def zeros(s): return np.zeros(n_(s))
def db(x): return 10 ** (x / 20)
def secs(x): return np.arange(len(x)) / SR

# ---------- filters (causal, so nothing rings before it is hit) ----------

def _sos(kind, f, o): return sg.butter(o, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, 0.97), kind, output="sos")
def lp(x, f, o=2): return sg.sosfilt(_sos("low", f, o), x)
def hp(x, f, o=2): return sg.sosfilt(_sos("high", f, o), x)
def bp(x, lo, hi, o=2): return hp(lp(x, hi, o), lo, o)
def bell(x, f, q, gain_db):
    a, w = 10 ** (gain_db / 40), TAU * f / SR; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * a, -2 * np.cos(w), 1 - al * a]); c = np.array([1 + al / a, -2 * np.cos(w), 1 - al / a])
    return sg.lfilter(b / c[0], c / c[0], x)
def around(fn, x, reps=2):
    """Runs a filter over a loop until it has settled, so the end meets the start."""
    return fn(np.tile(x, reps))[-len(x):]

def shape(x, gain):
    """Circular spectral shaping. gain(f) -> amplitude. Seamless on loops, use on steady noise only."""
    return np.fft.irfft(np.fft.rfft(x) * gain(np.fft.rfftfreq(len(x), 1 / SR)), len(x))
def sweep(x, gain, win=512):
    """Noise through a filter that moves: gain(f[:, None], t[None, :])."""
    pad = win * 2; f, t, z = sg.stft(np.pad(x, (0, pad)), SR, nperseg=win, noverlap=win * 3 // 4)
    y = sg.istft(z * gain(f[:, None], t[None, :]), SR, nperseg=win, noverlap=win * 3 // 4)[1]
    return y[:len(x)]
def band(f, lo, hi, s=0.35):
    """A soft band in log frequency for shape() and sweep()."""
    g = np.log2(np.maximum(f, 1.0)); return 1 / (1 + np.exp(-(g - np.log2(lo)) / s * 2)) / (1 + np.exp((g - np.log2(hi)) / s * 2))

def noise(s, r, slope=0.0, lo=20):
    """Noise that loops. slope 0 white, -1 pink, -2 brown."""
    n = s if isinstance(s, (int, np.integer)) else n_(s)
    x = shape(r.standard_normal(n), lambda f: np.maximum(f, lo) ** (slope / 2) * (f > 0))
    return x / (np.std(x) + 1e-12)
def wander(s, r, hz, depth=1.0):
    """Slow random curve around 0, about +-1, that loops."""
    n = s if isinstance(s, (int, np.integer)) else n_(s)
    x = shape(r.standard_normal(n), lambda f: (f > 0) * np.exp(-(f / hz) ** 2)); return depth * x / (np.std(x) * 1.6 + 1e-12)

# ---------- envelopes ----------

def decay(s, tau, attack=0.0005):
    t = np.arange(n_(s)) / SR; return np.minimum(1, t / max(attack, 1e-5)) * np.exp(-np.maximum(0, t - attack) / tau)
def ramp(s, *pts):
    """Line through (time, value) points."""
    t = np.arange(n_(s)) / SR; return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def swell(s, up, down):
    t = np.arange(n_(s)) / SR; d = t[-1]; a = np.clip(t / up, 0, 1); b = np.clip((d - t) / down, 0, 1); return np.sin(a * np.pi / 2) ** 2 * np.sin(b * np.pi / 2) ** 2

# ---------- forces ----------

def hits(s, times, amps=1.0, width=0.0003):
    """Contact forces: raised-cosine pulses of unit area. A wider pulse is a softer contact and excites fewer high modes."""
    x = np.zeros(n_(s) if not isinstance(s, (int, np.integer)) else s); times = np.atleast_1d(times); amps = np.broadcast_to(amps, times.shape); width = np.broadcast_to(width, times.shape)
    for t0, a, w in zip(times, amps, width):
        m = max(3, int(w * SR * 2) + 1); i = int(t0 * SR); fr = t0 * SR - i
        k = np.arange(m) - fr; p = np.where((k >= 0) & (k <= m - 1), 0.5 - 0.5 * np.cos(TAU * np.clip(k, 0, m - 1) / (m - 1)), 0); p /= p.sum() + 1e-9
        if i < len(x): x[i:i + m] += a * p[:max(0, len(x) - i)]
    return x
def bounces(t0, gap, e, r, count=9, jitter=0.08):
    """A dropped thing: each hop shorter and softer by e."""
    t, a, out = t0, 1.0, []
    for _ in range(count):
        out.append((t, a)); t += gap; gap *= e * r.uniform(1 - jitter, 1 + jitter); a *= e * r.uniform(1 - jitter, 1 + jitter)
        if gap < 0.004: break
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])
def stickslip(s, rate, r, jitter=0.25, width=0.0004, amp=None):
    """Creaks and groans: something sticks, lets go, sticks again. rate is a number or a curve in slips per second."""
    n = n_(s) if not isinstance(s, (int, np.integer)) else s; rate = np.broadcast_to(np.asarray(rate, float), (n,)); amp = np.ones(n) if amp is None else np.broadcast_to(amp, (n,))
    t, ts, am = 0.0, [], []
    while t * SR < n - 1:
        i = int(t * SR); ts.append(t); am.append(amp[i] * r.uniform(0.55, 1.0)); t += max(1 / max(rate[i], 0.5) * r.uniform(1 - jitter, 1 + jitter), 1 / SR * 4)
    return hits(n, np.array(ts), np.array(am), width)
def grit(s, density, r, env=None, width=0.00006, power=2.5):
    """Many tiny contacts at random times and sizes: sand, rust, brushes, paper fibers, rain."""
    n = n_(s) if not isinstance(s, (int, np.integer)) else s; env = np.ones(n) if env is None else np.broadcast_to(env, (n,))
    c = np.cumsum(env); total = r.poisson(density * c[-1] / SR); idx = np.searchsorted(c, r.uniform(0, c[-1], total)).clip(0, n - 1)
    x = np.zeros(n); np.add.at(x, idx, r.uniform(0, 1, total) ** power * r.choice([-1, 1], total) * np.sqrt(env[idx])); w = max(1, int(width * SR))
    return np.convolve(x, np.hanning(w + 2)[1:-1] / max(1, w * 0.5), "same") if w > 1 else x

# ---------- bodies ----------

class Body:
    """A set of modes: frequency, ring time, amplitude."""
    def __init__(self, f, tau, a): self.f, self.tau, self.a = np.asarray(f, float), np.asarray(tau, float), np.asarray(a, float)
    def __call__(self, x):
        y = np.zeros(len(x))
        for f, t, a in zip(self.f, self.tau, self.a):
            if not 20 < f < 19000: continue
            q, w = np.exp(-1 / (t * SR)), TAU * f / SR; y += a * sg.lfilter([0, np.sin(w)], [1, -2 * q * np.cos(w), q * q], x)
        return y
    def __add__(self, o): return Body(np.r_[self.f, o.f], np.r_[self.tau, o.tau], np.r_[self.a, o.a])
    def scale(self, k=1.0, gain=1.0, ring=1.0): return Body(self.f * k, self.tau * ring, self.a * gain)

def radiates(f, size, order=1):
    """Small things cannot push low notes into the air. Below about 343 / (pi * size) Hz the sound falls off."""
    g = np.asarray(f, float) * np.pi * size / 343; return (g / np.sqrt(1 + g * g)) ** order
def _tau(f, eta, most): return np.minimum(1 / (np.pi * f * eta), most)
_BEAM = np.array([4.7300, 7.8532, 10.9956, 14.1372, 17.2788, 20.4204, 23.5619, 26.7035]) ** 2 / (TAU * np.sqrt(12))
def bar(length, thick, r, eta=0.006, wide=None, c=5100, n=7, most=0.7, tilt=0.0):
    """A free steel bar: wrench, bolt, ratchet, crowbar. Inharmonic on purpose, that is why steel does not sound like a note."""
    f = _BEAM[:n] * c * thick / length ** 2
    if wide: f = np.r_[f, _BEAM[:n - 2] * c * wide / length ** 2 * 0.93]
    f = f * r.uniform(0.985, 1.015, len(f)); a = r.uniform(0.35, 1, len(f)) * (f / f.min()) ** -tilt * radiates(f, 2.5 * max(thick, wide or 0)); return Body(f, _tau(f, eta, most), a)
def panel(a, b, h, r, eta=0.02, n=60, top=6000, c=5300, most=0.5, tilt=0.1, low=30):
    """Sheet metal: many close modes. h is the effective thickness, ribs make a panel act thicker."""
    m = np.arange(1, 60); f = (0.453 * c * h * ((m[:, None] / a) ** 2 + (m[None, :] / b) ** 2)).ravel(); f = np.sort(f[(f > low) & (f < top)])
    if len(f) > n: f = f[np.unique(np.geomspace(1, len(f), n).astype(int) - 1)]
    f = f * r.uniform(0.98, 1.02, len(f)); g = r.uniform(0.2, 1, len(f)) * (f / f[0]) ** -tilt * radiates(f, min(a, b), 1.5); return Body(f, _tau(f, eta, most), g)
def lump(lo, hi, n, r, eta=0.03, most=0.3, tilt=0.0, size=0.15):
    """A compact casting or assembly: modes scattered between lo and hi."""
    f = np.sort(np.exp(r.uniform(np.log(lo), np.log(hi), n))); g = r.uniform(0.3, 1, n) * (f / f[0]) ** -tilt * radiates(f, size, 1.5); return Body(f, _tau(f, eta, most), g)
def wood(lo, hi, n, r, eta=0.045, size=0.35): return lump(lo, hi, n, r, eta, 0.12, 0.3, size)
def plastic(lo, hi, n, r): return lump(lo, hi, n, r, 0.07, 0.05, 0.1, 0.06)
def air(fs, r, q=8): fs = np.atleast_1d(np.asarray(fs, float)); return Body(fs, q / (np.pi * fs), np.ones(len(fs)))
def tube(length, r, c=343, n=6, q=14, closed=True):
    """Air in a pipe or hose."""
    k = (2 * np.arange(n) + 1) / 4 if closed else (np.arange(n) + 1) / 2; f = k * c / length; return Body(f, q / (np.pi * f), 1 / (1 + 0.5 * np.arange(n)))

def pluck(f, s, r, bright=0.5, ring=0.996, pick=0.17, body=None):
    """A plucked string (Karplus-Strong with a fractional delay). Guitars in the radio, wires, springs."""
    n = n_(s); d = SR / f - 0.5; i = int(d); fr = d - i; e = r.standard_normal(i + 1); e = lp(e, 800 + 9000 * bright, 1); e -= e.mean()
    x = np.zeros(n); x[:min(n, len(e))] = e[:n]; k = max(1, int(i * pick)); x[k:] -= x[:-k].copy() * 0.9
    a = np.zeros(i + 3); a[0] = 1; g = ring ** (110 / max(f, 40) * 2.0); s1 = 0.5 + 0.35 * bright; s0 = 1 - s1; a[i] -= g * s1 * (1 - fr); a[i + 1] -= g * (s1 * fr + s0 * (1 - fr)); a[i + 2] -= g * s0 * fr
    y = sg.lfilter([1], a, x); return y if body is None else y + body(y)

def bubble(radius, r, s=None, rise=0.12, depth=1.0):
    """One bubble in a liquid (Minnaert). radius in mm. Rises in pitch as it nears the surface."""
    f = 3260 / radius; d = 0.13 / radius + 0.0072 * radius ** -1.5; tau = 1 / (np.pi * f * d) * 0.45 if d > 0 else 0.02; tau = np.clip(tau, 0.002, 0.05); s = s or tau * 6
    t = np.arange(n_(s)) / SR; ph = TAU * (f * t + f * rise / tau * t * t / 8); return depth * np.sin(ph) * np.exp(-t / tau) * np.minimum(1, t / 0.0006)

def squeal(s, f, r, rough=0.25, parts=(1, .5, .3, .18, .1), wobble=0.01, hz=14):
    """Rubber or dry steel singing: a sawtoothed oscillation with an unsteady pitch, never a clean tone."""
    n = n_(s) if not isinstance(s, (int, np.integer)) else s; f = np.broadcast_to(np.asarray(f, float), (n,)); ph = np.cumsum(f * (1 + wobble * wander(n, r, hz))) / SR * TAU
    y = sum(a * np.sin((k + 1) * ph + r.uniform(0, TAU)) for k, a in enumerate(parts)); return y * (1 + rough * wander(n, r, 90)) 

# ---------- space, assembly, level ----------

def put(total, *parts):
    """put(seconds, (signal, at, gain), ...)"""
    y = zeros(total)
    for p in parts:
        x, at, g = (tuple(p) + (0.0, 1.0))[:3] if isinstance(p, tuple) and len(p) < 3 else p
        i = int(at * SR); m = min(len(x), len(y) - i)
        if m > 0: y[i:i + m] += g * x[:m]
    return y
def unit(x, peak=1.0): return x * (peak / (np.max(np.abs(x)) + 1e-12))
def room(x, r, wet=0.16, t60=0.32, tone=3200, tail=0.35):
    """The first reflections of a concrete workshop, baked in lightly. The game adds the rest."""
    n = n_(tail); t = np.arange(n) / SR; h = np.zeros(n)
    for d in (0.0031, 0.0054, 0.0087, 0.0126, 0.0171, 0.0234): h[int(d * r.uniform(0.9, 1.1) * SR)] += r.choice([-1, 1]) * np.exp(-d / 0.02) * 0.8
    late = r.standard_normal(n) * 10 ** (-3 * t / t60) * np.clip((t - 0.008) / 0.02, 0, 1); h += late * 0.07; h = lp(h, tone, 1)
    return np.pad(x, (0, n)) + wet * sg.fftconvolve(np.pad(x, (0, n)), h)[:len(x) + n]
def rub(s, vel, r, lo=900, hi=6000, chat=0.0, rate=300):
    """Dry friction: the band moves up and the level grows with speed. vel is a curve 0..1."""
    n = n_(s); v = np.interp(np.arange(n), np.linspace(0, n - 1, len(vel)), vel); tt = np.arange(n) / SR
    x = sweep(r.standard_normal(n), lambda f, t: band(f, lo * (0.6 + 0.7 * np.interp(t, tt, v)), hi * (0.45 + 0.75 * np.interp(t, tt, v)))) * v ** 1.4
    if chat: x = x * (1 - chat) + chat * x * np.clip(1 + 1.6 * wander(n, r, rate), 0, 4)
    return x

_HS = (1681.974450955533, 3.999843853973347, 0.7071752369554196); _HP = (38.13547087602444, 0.5003270373238773)
def kweight(x):
    k = np.tan(np.pi * _HS[0] / SR); vh = 10 ** (_HS[1] / 20); vb = vh ** 0.4996667741545416; q = _HS[2]; a0 = 1 + k / q + k * k
    x = sg.lfilter(np.array([vh + vb * k / q + k * k, 2 * (k * k - vh), vh - vb * k / q + k * k]) / a0, [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x, axis=-1)
    k = np.tan(np.pi * _HP[0] / SR); q = _HP[1]; a0 = 1 + k / q + k * k; return sg.lfilter([1, -2, 1], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x, axis=-1)
def loudness(x, win=0.1):
    """Loudest K-weighted window in dB, near LUFS for mono. win=0 takes the whole file."""
    y = kweight(x); p = y ** 2 if y.ndim == 1 else (y ** 2).sum(0) / 2 * 1.0
    if win and len(p) > win * SR: c = np.cumsum(np.r_[0, p]); w = int(win * SR); m = (c[w:] - c[:-w]).max() / w
    elif win: m = p.sum() / (win * SR)
    else: m = p.mean()
    return -0.691 + 10 * np.log10(m + 1e-12)
def limit(x, top=0.86, knee=0.6):
    a = np.abs(x); return np.where(a <= knee, x, np.sign(x) * (knee + (top - knee) * np.tanh((a - knee) / (top - knee))))
def finish(x, loud=-20.0, loop=False, head=0.002, floor=-58, out=0.02, top=0.86):
    """Trims, removes DC, fades the ends, brings to a common loudness without clipping."""
    x = np.asarray(x, float)
    if loop:
        x = x - x.mean(axis=-1, keepdims=True); x = x * db(loud - loudness(x, 0)); return limit(x, top)
    x = hp(np.pad(x, (n_(0.004), 0)), 24, 1); a = np.abs(x); lim = a.max() * db(floor); on = np.flatnonzero(a > a.max() * db(-42)); live = np.flatnonzero(a > lim)
    i, j = max(0, on[0] - n_(head)), min(len(x), live[-1] + n_(0.01)); x = x[i:j].copy(); fi, fo = n_(min(head, 0.002)), min(n_(out), len(x) // 3)
    x[:fi] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi); x[-fo:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(fo) + 1) / fo)
    return limit(x * db(loud - loudness(x)), top)

# ---------- registry ----------

SOUNDS = {}
def snd(id, n=1, bus="Tools", db=-6.0, dur=(0.02, 1.5), cen=(100, 9000), near=2.5, far=30.0, loop=False, pitch=0.04, loud=-20.0, stereo=False, group="tools", about="", **extra):
    """Registers a recipe fn(r, i) -> samples. dur and cen say what the real thing measures; check.py holds the result against them."""
    def reg(fn): SOUNDS[id] = dict(fn=fn, n=n, bus=bus, db=db, dur=dur, cen=cen, near=near, far=far, loop=loop, pitch=0.0 if loop else pitch, loud=loud, stereo=stereo, group=group, about=about, extra=extra); return fn
    return reg
