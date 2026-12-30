"""Measures the recordings made by tests/audio/record_engine.gd: is each fault different from the healthy engine, in the way it should be, and different from the others?

python listen.py <folder> [picture.png]
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from synth import SR, bp, loudness
from scipy.signal import hilbert, decimate

BANDS = dict(low=(60, 250), body=(250, 900), mid=(900, 2500), high=(2500, 6000), air=(6000, 14000)); IDLE = dict(i2=950, i4=850, i6=750, v8=680)
def level(x): return 10 * np.log10((x ** 2).mean() + 1e-12)
def env(x, lo, hi): e = np.abs(hilbert(bp(x, lo, hi, 3))); return decimate(decimate(decimate(e, 7), 7), 3)   # 300 Hz
def beat(e, f, tol=.06):
    """How deep the envelope swings at a rate: 0 none, 1 fully on and off."""
    w = e * np.hanning(len(e)); X = np.abs(np.fft.rfft(w - w.mean(), 1 << 15)); q = np.fft.rfftfreq(1 << 15, 1 / 300); m = (q > f * (1 - tol)) & (q < f * (1 + tol)); return float(2 * X[m].max() / (w.sum() + 1e-12))
def tone(x, lo, hi):
    """Strongest narrow line in a band over the median around it, dB."""
    n = 1 << 13; P = np.mean([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(x) - n, n // 2)], 0); f = np.fft.rfftfreq(n, 1 / SR); m = (f > lo) & (f < hi); return float(10 * np.log10(P[m].max() / np.median(P[m]))), float(f[m][P[m].argmax()])
def features(x, kind="i4"):
    c = IDLE[kind] / 120; d = {k: level(bp(x, *b, 3)) for k, b in BANDS.items()}; b, h, l = env(x, *BANDS["body"]), env(x, *BANDS["high"]), env(x, 60, 250)
    d.update(loud=loudness(x, 0), body_1=beat(b, c), high_1=beat(h, c), high_3=beat(h, 3 * c), mid_pump=beat(env(x, 700, 2200), 2.5 * c), low_1=beat(l, c), tone=tone(x, 1800, 4000)[0], tone_hz=tone(x, 1800, 4000)[1], crest_high=20 * np.log10(np.abs(bp(x, *BANDS["high"], 3)).max() / (bp(x, *BANDS["high"], 3).std() + 1e-9)))
    w = int(300 / c); n = len(l) // w; y = l[:n * w].reshape(n, w); y = y / (np.linalg.norm(y, axis=1, keepdims=True) + 1e-9); d["uneven"] = float(1 - np.mean((y[1:] * y[:-1]).sum(1))); d["drift"] = float(np.std([level(q) for q in np.array_split(x, 12)])); return d
# feature, sign, least change against the healthy engine
SHOULD = {"bigEnd": [("body_1", 1, .10), ("body", 1, 1.5)], "tappets": [("high", 1, 3), ("high_3", 1, .05)], "manifold+blowing": [("high_1", 1, .15), ("air", 1, 4)], "belt": [("tone", 1, 6)], "waterPump+tick": [("mid", 1, 1), ("mid_pump", 1, .08)],
    "plugs": [("uneven", 1, .01)], "burntValve": [("low_1", 1, .08)], "vacuumLeak": [("air", 1, 5)], "exhaust": [("loud", 1, 2), ("mid", 1, 3)], "heatShield": [("high", 1, 3), ("mid", 1, 2)]}

def main(folder, pic=None):
    R = {p.stem: check.mono(check.read(p)) for p in sorted(Path(folder).glob("*.wav"))}; F = {}; base = features(R["i4__idle"]); print("i4 healthy idle:", {k: round(v, 2) for k, v in base.items()}); fails = 0
    for k, x in R.items():
        a = k.split("_"); 
        if a[-1] == "idle" and a[0] == "i4": F[a[1]] = features(x)
    for f, want in SHOULD.items():
        if f not in F: continue
        got = [(n, F[f][n] - base[n], s, m) for n, s, m in want]; ok = all(d * s >= m for _, d, s, m in got); fails += not ok; print("%s %-17s" % ("  " if ok else "??", f), "  ".join("%s %+.2f (at least %+.2f)" % (n, d, s * m) for n, d, s, m in got), "| loud %+.1f dB" % (F[f]["loud"] - base["loud"]))
    keys = [k for k in base if k != "tone_hz"]; sc = np.array([{"body_1": .1, "high_1": .15, "high_3": .06, "mid_pump": .08, "low_1": .1, "uneven": .02, "tone": 6, "drift": 1}.get(k, 3.0) for k in keys]); M = {n: np.array([v[k] for k in keys]) / sc for n, v in F.items()}; n = list(M); D = np.array([[np.linalg.norm(M[a] - M[b]) for b in n] for a in n]) + np.eye(len(n)) * 99
    print("closest pairs:"); s = sorted(((D[i, j], n[i] or "healthy", n[j] or "healthy") for i in range(len(n)) for j in range(i)))[:6]; [print("   %.1f  %s / %s" % p) for p in s]
    for k, x in R.items():
        if "_rev" in k or "_start" in k or "_drive" in k: h = np.array_split(x, 10); print("%-26s peak %.2f  loudness per tenth: %s" % (k, np.abs(x).max(), " ".join("%.0f" % max(-70, loudness(q, 0)) for q in h)))
    if pic: check.draw([(k + " c%d" % check.centroid(x), x[:int(1.2 * SR)] if "idle" in k else x) for k, x in R.items()], pic)
    print("%d faults not as described" % fails)
if __name__ == "__main__": main(*sys.argv[1:])
