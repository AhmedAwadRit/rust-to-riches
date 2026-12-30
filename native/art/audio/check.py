"""Measures and draws sounds. Nobody can listen here, so this is the ear.

python check.py    every file in assets/audio against what the real thing should measure (same as build.py --check)

"""
import sys, json, wave
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from synth import SR, loudness, kweight
from scipy import signal as sg
NATIVE = HERE.parent.parent; OUT = NATIVE / "assets" / "audio"

def read(p):
    with wave.open(str(p)) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; c = w.getnchannels(); assert w.getframerate() == SR
    return x.reshape(-1, c).T if c > 1 else x
def mono(x): return x if x.ndim == 1 else x.mean(0)
def centroid(x):
    x = mono(x); X = np.abs(np.fft.rfft(x * 1.0)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); X[f < 30] = 0; return float((X * f).sum() / (X.sum() + 1e-20))
def attack(x):
    """Milliseconds from 10 to 90 percent of the first strong rise."""
    e = np.abs(mono(x)); k = max(3, int(SR * .0005)); e = np.convolve(e, np.ones(k) / k, "same"); p = e.max(); hit = np.argmax(e > .9 * p); low = np.flatnonzero(e[:hit + 1] < .1 * p); return (hit - (low[-1] if len(low) else 0)) / SR * 1000
def seam(x):
    """The step across the loop point against the ordinary steps in the file. Near or under 1 is inaudible."""
    x = mono(x); d = np.abs(np.diff(x)); return float(abs(x[0] - x[-1]) / (np.percentile(d, 99) + 1e-9))
def seam_level(x):
    """Level change across the loop point in dB, 50 ms either side, against how much 50 ms windows usually differ."""
    x = mono(x); w = int(.05 * SR); p = 10 * np.log10(np.convolve(x * x, np.ones(w) / w, "valid")[::w // 2] + 1e-9); a = 10 * np.log10((x[-w:] ** 2).mean() + 1e-9); b = 10 * np.log10((x[:w] ** 2).mean() + 1e-9)
    return float(abs(a - b)), float(np.percentile(np.abs(p[2:] - p[:-2]), 95)) if len(p) > 4 else 99.
def crest(x): x = mono(x); return float(20 * np.log10(np.abs(x).max() / (x.std() + 1e-9)))

def draw(items, out, cols=6, title=""):
    """items: [(label, samples)]. Waveform above, log-frequency spectrogram below."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = -(-len(items) // cols); fig, ax = plt.subplots(rows * 2, cols, figsize=(cols * 3.1, rows * 3.0), squeeze=False, gridspec_kw=dict(height_ratios=[1, 2.2] * rows, hspace=.32, wspace=.16)); [a.axis("off") for a in ax.ravel()]
    for i, (label, x) in enumerate(items):
        x = mono(x); r, c = divmod(i, cols); a, b = ax[r * 2][c], ax[r * 2 + 1][c]; t = np.arange(len(x)) / SR; k = max(1, len(x) // 4000); m = len(x) // k * k; q = x[:m].reshape(-1, k)
        a.fill_between(t[:m:k], q.min(1), q.max(1), color="#1B1E22", lw=0.4); a.set_xlim(0, t[-1]); a.set_ylim(-1, 1); a.set_title(label, fontsize=7.5, pad=2)
        n = 256 if len(x) < SR * .15 else 1024; n = min(n, len(x)); hop = max(16, (len(x) - n) // 260 + 1); at = np.arange(0, max(1, len(x) - n + 1), hop); S = np.abs(np.fft.rfft(x[at[:, None] + np.arange(n)] * np.hanning(n), 2048)).T ** 2
        lf = np.geomspace(50, 20000, 150); q = np.array([S[max(1, int(u * .985 * 2048 / SR)):max(2, int(u * 1.015 * 2048 / SR) + 1)].mean(0) for u in lf]); q = 10 * np.log10(q + 1e-12)
        b.axis("on"); b.imshow(q, origin="lower", aspect="auto", cmap="magma", vmin=q.max() - 65, vmax=q.max(), extent=[0, t[-1], 0, 150]); y = [np.searchsorted(lf, v) for v in (100, 300, 1000, 3000, 10000)]; b.set_yticks(y); b.set_yticklabels(["100", "300", "1k", "3k", "10k"], fontsize=6); b.tick_params(labelsize=6)
    fig.suptitle(title, fontsize=9); fig.savefig(out, dpi=95, bbox_inches="tight"); plt.close(fig)

def table(): return json.loads((NATIVE / "audio" / "sounds.json").read_text("utf-8"))["sounds"]
if __name__ == "__main__":
    import build; build.measure()
