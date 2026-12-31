"""People who murmur: a mouth that stays nearly shut, with the melody and the pauses of the sentence on screen. No words, no language.

The game makes every line itself (audio/murmur.gd), because each person has a voice of their own and a line has to last as long as the mouth moves.
This file is the same arithmetic in Python, sample for sample, to measure it and to render the auctioneer's chant. Change both or neither:
tests/audio/test_murmur.gd compares them.   python voice.py            writes audio/voices.json from art/people/cast.py
"""
import math, sys, json, hashlib
from pathlib import Path
import numpy as np
RATE = 11025; HOP = 32; TAU = 2 * math.pi
VOWELS = [(470, 1300), (400, 1020), (380, 1820), (480, 900), (540, 1650), (620, 1200)]
LOCUS = [1050, 1450, 1750]
PAUSE = {",": .13, ".": .22, "!": .20, "?": .24}
# mood: pitch, range, tempo, how much of a syllable is voiced, attack in seconds, roughness, brightness
MOODS = {"": (1, 1, 1, .90, .030, 0, 0), "happy": (1.05, 1.30, 1.04, .90, .026, 0, .10), "annoyed": (.97, .70, .95, .84, .018, .12, .05), "angry": (1.10, 1.50, 1.16, .66, .008, .35, .30), "shocked": (1.16, 1.35, 1.06, .84, .016, 0, .10)}

class Dice:
    def __init__(s, seed): s.x = seed & 0x7fffffff
    def one(s): s.x = (s.x * 1103515245 + 12345) & 0x7fffffff; return (s.x >> 8) / 8388607.0
    def span(s, a, b): return a + (b - a) * s.one()

def clauses(line):
    """[[syllables, how it ends], ...]. A comma inside a number is no pause."""
    out = []; n = 0; vowel = False
    for i, c in enumerate(line.lower()):
        after = line[i + 1] if i + 1 < len(line) else " "
        v = c in "aeiouy"
        if v and not vowel or c.isdigit(): n += 1
        vowel = v
        end = "," if c in ",;:" else c if c in ".!?" else ""
        if end and not after.isdigit():
            if n: out.append([n, end]); n = 0
            elif out and end in "!?": out[-1][1] = end
    if n: out.append([n, "."])
    return out or [[3, "."]]

def fit(cl, sec):
    """Fewer pauses if there is no time for them: the two shortest neighbors become one."""
    cl = [list(c) for c in cl]
    while len(cl) > 1 and (sec - sum(PAUSE[c[1]] for c in cl[:-1])) / len(cl) < .42:
        k = min(range(len(cl) - 1), key=lambda i: cl[i][0] + cl[i + 1][0]); cl[k] = [cl[k][0] + cl[k + 1][0], cl[k + 1][1]]; del cl[k + 1]
    return cl

def plan(line, sec, v, mood, d):
    """Curves as lists of (second, value): pitch, first and second formant, voice, breath."""
    m = MOODS.get(mood, MOODS[""]); cl = fit(clauses(line), sec); rests = sum(PAUSE[c[1]] for c in cl[:-1]); count = sum(c[0] for c in cl); t = 0.0
    hz, f1, f2, av, an, syl = [], [], [], [(0.0, 0.0)], [(0.0, 0.0)], []
    base = v["pitch"] * m[0]; wide = m[1]
    for ci, (n, end) in enumerate(cl):
        room = (sec - rests) * n / count; k = max(1, int(round(room * v["tempo"] * m[2]))); w = []; beat = 1 if d.one() < .5 else 0; loud = []
        for j in range(k):
            hit = (j + beat) % 2 == 0 and d.one() < .85; loud.append(hit); w.append(d.span(.78, 1.12) * (1.18 if hit else 1.0) * (1.30 if j == k - 1 else 1.0))
        for _ in range(4):
            s = room / sum(w); w = [min(max(x * s, .09), .22) for x in w]
        whole = sum(w); drop = 1.04 - .06 * ci / max(1, len(cl) - 1)
        for j in range(k):
            u = (j + .5) / k; q = w[j]; on = q * m[3]; p = base * drop * (1 + wide * (.13 - .25 * u + (.15 if loud[j] else -.05))) * d.span(.975, 1.025); level = (1.0 if loud[j] else .72) * d.span(.9, 1.05) * (1.0 - .22 * u)
            kind = int(d.one() * 4); vo = VOWELS[int(d.one() * 5.999)]; lo = LOCUS[int(d.one() * 2.999)]; rise = min(m[4], on * .3); last = j == k - 1
            a, b = 1.0, 1.0
            if last: a, b = {".": (1.0, .78), "!": (1.10, .82), ",": (.97, 1.09), "?": (1.0, 1.18 + .42 * max(wide, .8))}[end]
            hz += [(t, p * (a if last else .98)), (t + on * .45, p * ((a + b) * .5 if last else 1.02)), (t + on * .80, p * b)]
            shut = (.30, .0, .55, .12)[kind]; hold = min((.030, .034, .020, .042)[kind], on * .3)
            f1 += [(t, 260.0), (t + hold, 300.0), (t + on * .5, float(vo[0])), (t + on, 330.0)]; f2 += [(t, float(lo)), (t + hold, float(lo)), (t + on * .5, float(vo[1])), (t + on, (vo[1] + 1300) * .5)]
            av += [(t, 0.0 if j == 0 else shut * level * .8), (t + hold, shut * level), (t + hold + rise, level), (t + on * .72, level * .86), (t + on, level * (0.0 if last or m[3] < .8 else .25))]
            an += [(t, .02), (t + hold * .7, (.05, .16, .03, .34)[kind]), (t + hold + rise, .05), (t + on, .03)]
            if m[3] < .8 and not last: av.append((t + q - .001, 0.0))
            syl.append((t, q)); t += q
        t += room - whole
        if ci < len(cl) - 1: av.append((t, 0.0)); an += [(t + .01, .0)]; t += PAUSE[end]; av.append((t - .001, 0.0)); an += [(t - .02, 0.0)]
    av.append((sec, 0.0)); an.append((sec, 0.0)); return hz, f1, f2, av, an, syl

def pulse(bright):
    """One turn of the vocal folds: harmonics that fall off, all in step."""
    e = 1.02 - .30 * bright; t = [sum(math.cos(TAU * k * i / 256) * k ** -e for k in range(1, 15)) for i in range(256)]; return t + [t[0]]

class Curve:
    def __init__(s, pts): s.p = pts; s.i = 0
    def at(s, t):
        p = s.p
        while s.i < len(p) - 1 and p[s.i + 1][0] <= t: s.i += 1
        a = p[s.i]
        if s.i == len(p) - 1 or t <= a[0]: return a[1]
        b = p[s.i + 1]; return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])

def sing(curves, sec, v, mood, d):
    """Folds, throat and a mouth that hardly opens. curves: hz, f1, f2, voice, breath."""
    m = MOODS.get(mood, MOODS[""]); n = int(sec * RATE); out = np.zeros(n, np.float32); hz, f1, f2, av, an = [Curve(c) for c in curves[:5]]; bright = min(v["bright"] + m[6], 1.0); rough = min(v["rough"] + m[5], 1.0); tab = pulse(bright); size = v["size"]
    ph = 0.0; cyc = 1.0; per = 1.0; odd = False; wob = 0.0; wob2 = 0.0; r1 = r2 = s1 = s2 = q1 = q2 = 0.0; hum = 0.0; l1 = 0.0; l2 = 0.0; va = 0.0; na = 0.0; f = hz.at(0.0); soft = 1 - math.exp(-TAU * (3300 + 700 * bright) / RATE); low = 1 - math.exp(-TAU * 330 / RATE); hx = 0.0; hy = 0.0
    k3 = math.exp(-math.pi * 280 / RATE); c1 = 2 * k3 * math.cos(TAU * min(2550 * size, 4900) / RATE); c2 = -k3 * k3; c0 = 1 - c1 - c2; i = 0
    while i < n:
        t = i / RATE; wob += (d.span(-1, 1) - wob) * .06; wob2 += (wob - wob2) * .10; f += (hz.at(t) - f) * .30; step = f * (1 + .035 * wob2) / RATE; g1 = f1.at(t) * size; g2 = f2.at(t) * size; vb = av.at(t); nb = an.at(t) * v["breath"]
        k1 = math.exp(-math.pi * 120 / RATE); a1 = 2 * k1 * math.cos(TAU * g1 / RATE); a2 = -k1 * k1; a0 = 1 - a1 - a2; k2 = math.exp(-math.pi * 190 / RATE); b1 = 2 * k2 * math.cos(TAU * g2 / RATE); b2 = -k2 * k2; b0 = 1 - b1 - b2; dv = (vb - va) / HOP; dn = (nb - na) / HOP
        for j in range(i, min(i + HOP, n)):
            va += dv; na += dn; ph += step * per
            if ph >= 1.0: ph -= 1.0; odd = not odd; per = 1 + d.span(-.030, .030) * (.25 + rough); cyc = 1 + d.span(-.16, .16) * (.2 + rough) - (.30 * rough if odd else 0.0)
            x = ph * 256.0; k = int(x); x -= k; d.x = (d.x * 1103515245 + 12345) & 0x7fffffff; src = (tab[k] + (tab[k + 1] - tab[k]) * x) * va * cyc + (d.x / 1073741824.0 - 1.0) * na
            y = a0 * src + a1 * r1 + a2 * r2; r2 = r1; r1 = y; z = b0 * y + b1 * s1 + b2 * s2; s2 = s1; s1 = z; o = c0 * z + c1 * q1 + c2 * q2; q2 = q1; q1 = o; hum += (src - hum) * low; o = o * .90 + hum * .20
            l1 += (o - l1) * soft; l2 += (l1 - l2) * soft; hy = l2 - hx + .985 * hy; hx = l2; out[j] = hy
        i += HOP
    return out

def level(x, rms=.10):
    """The same loudness for everybody, measured where there is voice; the few tall peaks are rounded."""
    e = [float(np.mean(x[i:i + 256].astype(float) ** 2)) for i in range(0, len(x) - 255, 256)]; top = max(e) if e else 0.0; on = [q for q in e if q > top * .03]; g = rms / math.sqrt(sum(on) / len(on)) if on and top > 0 else 0.0
    y = x * g; return (np.where(np.abs(y) > .5, np.sign(y) * (.5 + .35 * np.tanh((np.abs(y) - .5) / .35)), y)).astype(np.float32)

def murmur(v, line, sec, mood="", seed=1): d = Dice(seed); c = plan(line, sec, v, mood, d); return level(sing(c, sec, v, mood, d))

def voices():
    """Sex, years, weight and height are those the bodies were made with. The rest is each person's own, drawn from the id."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "people")); import cast
    out = {}
    for i, c in cast.CAST.items():
        s = c["shape"]; g = s["gender"]; y = c["years"]; r = np.random.default_rng(int(hashlib.md5(("voice " + i).encode()).hexdigest()[:8], 16)); own = r.normal(size=5).clip(-1.8, 1.8)
        man = 117 - .22 * (min(y, 55) - 20) + 1.0 * max(0, y - 60) - 26 * (s["height"] - .5) - 14 * (s["muscle"] - .5); woman = 217 - .80 * (y - 18) - 30 * (s["height"] - .5) - 20 * (s["weight"] - .5)
        out[i] = dict(pitch=round(float(np.clip(math.exp(g * math.log(man) + (1 - g) * math.log(woman)) * 2 ** (own[0] * .10), 85, 240)), 1), size=round(float(1.0 + .16 * (1 - g) - .16 * (s["height"] - .5) + .025 * own[1] + (.03 if y < 22 else 0)), 3), tempo=round(float(5.9 - .022 * (y - 25) + .38 * own[2]), 2),
            rough=round(float(np.clip(.10 + max(0, y - 45) * .010 + .30 * max(0, s["weight"] - .6) + .09 * own[3], 0, .6)), 2), breath=round(float(np.clip(.55 + .15 * (1 - g) + .006 * max(0, y - 55) + .14 * own[4], .3, 1.1)), 2), bright=round(float(np.clip(.42 - .003 * (y - 30) + .10 * own[1], .1, .8)), 2))
    out["rico_valdane"] = dict(pitch=136.0, size=1.06, tempo=7.2, rough=.06, breath=.45, bright=.95); return out     # quicker and brighter than anybody

if __name__ == "__main__":
    v = voices(); p = Path(__file__).resolve().parent.parent.parent / "audio" / "voices.json"; p.write_text("{\n" + ",\n".join('\t"%s": %s' % (k, json.dumps(v[k])) for k in sorted(v)) + "\n}\n", encoding="utf-8", newline="\n"); print(len(v), "voices", "pitch %.0f to %.0f" % (min(x["pitch"] for x in v.values()), max(x["pitch"] for x in v.values())))
