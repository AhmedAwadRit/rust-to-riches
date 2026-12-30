"""What shutters, car doors and hoods do to a sound. Measures the recordings of tests/audio/record_walls.gd.
python walls.py <folder> [<folder of an older version>]   levels in dB before the limiter, per band and K-weighted ("loud")."""
import sys
from pathlib import Path
import numpy as np
from synth import SR, kweight
from check import read
BANDS = {"30-300": (30, 300), "300-1k": (300, 1000), "1k-3k": (1000, 3000), "3k-9k": (3000, 9000)}

def levels(p):
    x = read(p); x = x if x.ndim > 1 else x[None]; n = x.shape[-1]; X = (np.abs(np.fft.rfft(x)) ** 2).mean(0) * 2 / n ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    k = np.mean([(kweight(c) ** 2).mean() for c in x]); return np.array([10 * np.log10(X[(f >= a) & (f < b)].sum() + 1e-12) for a, b in BANDS.values()] + [10 * np.log10(k + 1e-12)])
def main(new, old=None):
    L = {p.stem: levels(p) for p in sorted(Path(new).glob("*.wav"))}; O = {p.stem: levels(p) for p in Path(old).glob("*.wav")} if old else {}
    show = lambda v: " ".join("%7.1f" % q for q in v)
    print("%-26s %s" % ("", " ".join("%7s" % b for b in [*BANDS, "loud"])))
    for k, v in L.items(): print("%-26s %s%s" % (k, show(v), "   | against before: " + show(v - O[k]) if k in O else ""))
    print("\nwhat shutting it does")
    for a, b in (("road-hall-up", "road-hall-half"), ("road-hall-up", "road-hall-down"), ("horn_out-hall-up", "horn_out-hall-down"), ("engine_out-hall-up", "engine_out-hall-down"), ("air-hall-up", "air-hall-down"), ("shop-street-up", "shop-street-down"),
        ("shop-seat-door", "shop-seat-shut"), ("town-seat-door", "town-seat-shut"), ("horn-seat-door", "horn-seat-shut"), ("gear_shift-seat-door", "gear_shift-seat-shut"), ("engine-hall-hood", "engine-hall-shut"), ("engine-seat-hood", "engine-seat-shut"),
        ("shop-hall-up", "shop-hall-down"), ("bench-hall-up", "bench-hall-down"), ("road-street-up", "road-street-down"), ("night-hall-up", "night-hall-down"), ("air-street-up", "air-street-down")):
        if a in L and b in L: print("%-26s %s%s" % (b, show(L[b] - L[a]), "   | before: " + show(O[b] - O[a]) if a in O and b in O else ""))
if __name__ == "__main__": main(*sys.argv[1:])
