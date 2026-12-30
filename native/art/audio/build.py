"""Builds every sound of the game.

python build.py                 everything
python build.py ui_move engine  only these ids or groups ("cycle" is the engine loops)
python build.py --new           only what is not on disk yet
python build.py --table         only rewrite the tables
python build.py --check         measure what is on disk

A folder recordings/<id>/ with .wav files replaces the synthesized version of that id: recordings are trimmed, leveled and faded the same way.
Long sounds become Ogg Vorbis. Blender carries the encoder, so no other program is needed (BLENDER= overrides its path).
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
import sys, json, struct, subprocess, tempfile, zlib
from pathlib import Path
from multiprocessing import Pool
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
from synth import SR, SOUNDS, finish, loudness, limit
import foley_tools, foley_shop, ambience, music, engine, check
NATIVE = HERE.parent.parent; OUT = NATIVE / "assets" / "audio"; TABLES = NATIVE / "audio"; REC = HERE / "recordings"
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"); LONG = 10.0

# What happens now and then in a place. every: seconds, at random between the two.
EVENTS = {
    "harbor": [dict(id="gull", every=[6, 20], db=0), dict(id="ship_horn", every=[70, 180], db=-3)],
    "town_day": [dict(id="gull", every=[14, 45], db=-5), dict(id="car_pass", every=[12, 40], db=-7)],
    "town_night": [dict(id="car_pass", every=[40, 120], db=-10), dict(id="ship_horn", every=[120, 300], db=-6)],
    "garage_day": [dict(id="gull", every=[20, 60], db=-9), dict(id="car_pass", every=[25, 70], db=-13)],
    "garage_night": [dict(id="ship_horn", every=[120, 300], db=-10)],
    "crowd": [dict(id="cough", every=[6, 25], db=-3), dict(id="crowd_react", every=[25, 70], db=-9)],
    "wind": [], "traffic": [], "rain_roof": [], "rain_street": [],
}

def write(path, x, loop=False):
    """16-bit WAV with a hint of dither. Loops carry a sampler chunk, which Godot reads as "loop the whole file"."""
    path.parent.mkdir(parents=True, exist_ok=True); c = 1 if x.ndim == 1 else x.shape[0]; y = (x if c == 1 else x.T.ravel()); r = np.random.default_rng(len(y)); d = (r.random(len(y)) - r.random(len(y))) * (np.abs(y) > 0)
    data = np.clip(np.round(y * 32767 + d * .7), -32767, 32767).astype("<i2"); n = len(data) // c
    if not loop: data[:c] = 0; data[-c:] = 0
    raw = data.tobytes(); fmt = struct.pack("<HHIIHH", 1, c, SR, SR * 2 * c, 2 * c, 16); parts = [b"fmt " + struct.pack("<I", 16) + fmt]
    if loop: parts.append(b"smpl" + struct.pack("<I", 60) + struct.pack("<9I", 0, 0, 1000000000 // SR, 60, 0, 0, 0, 1, 0) + struct.pack("<6I", 0, 0, 0, n - 1, 0, 0))
    parts.append(b"data" + struct.pack("<I", len(raw)) + raw + (b"\0" if len(raw) & 1 else b"")); body = b"WAVE" + b"".join(parts); path.write_bytes(b"RIFF" + struct.pack("<I", len(body)) + body)

def recorded(id):
    d = REC / id; return sorted(d.glob("*.wav")) if d.is_dir() else []
def load_any(p):
    from scipy.io import wavfile; from scipy.signal import resample_poly
    sr, x = wavfile.read(p); x = x.astype(float) / (np.iinfo(x.dtype).max if np.issubdtype(x.dtype, np.integer) else 1); x = x.mean(1) if x.ndim > 1 else x; return x if sr == SR else resample_poly(x, SR, sr)
def names(id):
    d = SOUNDS[id]; n = len(recorded(id)) or d["n"]; ext = ".ogg" if d["loop"] and d["dur"][1] > LONG and d["dur"][0] >= LONG else ".wav"; return [f"{d['group']}/{id}{'' if n == 1 else '_%d' % (i + 1)}{ext}" for i in range(n)]
def one(a):
    try: return make(a)
    except Exception as e: return ("FAILED %s %s: %r" % (a[1], a[2] + 1, e), None)
def make(a):
    kind, id, i = a
    if kind == "cycle":
        x = finish(engine.JOBS[id]["fn"](), -20, True); write(OUT / "engine" / f"{id}.wav", x, True); return (id, round(loudness(x, 0), 2))
    d = SOUNDS[id]; rec = recorded(id); x = load_any(rec[i]) if rec else d["fn"](np.random.default_rng([zlib.crc32(id.encode()), i]), i); x = finish(x, d["loud"], d["loop"]); rel = names(id)[i]
    write((Path(TMP) if rel.endswith(".ogg") else OUT) / Path(rel).with_suffix(".wav"), x, d["loop"]); return (id, i)
TMP = os.path.join(tempfile.gettempdir(), "rtr_audio")

def ogg_seconds(p):
    """Length from the last page of an Ogg file. 0 if the file is broken or cut short."""
    d = p.read_bytes(); i = d.rfind(b"OggS"); return 0.0 if i <= 0 or not d[i + 5] & 4 else struct.unpack("<q", d[i + 6:i + 14])[0] / SR
PAD = 4096
def ogg_crc(d):
    c = 0
    for v in d: c = (c << 8 & 0xffffffff) ^ CRC[c >> 24 ^ v]
    return c
CRC = []
for i in range(256):
    c = i << 24
    for _ in range(8): c = (c << 1 ^ 0x04c11db7) & 0xffffffff if c & 0x80000000 else c << 1
    CRC.append(c)
def ogg_end(p, n):
    """End the sound after n samples: drop the packets that are not needed and say in the last page how much of the last packet counts."""
    d = p.read_bytes(); i = 0; pages = []; packets = []; part = b""
    while i < len(d):                                                # pages: (start, segment table); packets: (bytes, page, segments of that page up to its end)
        k = d[i + 26]; seg = d[i + 27:i + 27 + k]; q = i + 27 + k; pages.append((i, seg, struct.unpack("<q", d[i + 6:i + 14])[0]))
        for j, v in enumerate(seg):
            part += d[q:q + v]; q += v
            if v < 255: packets.append((part, len(pages) - 1, j + 1)); part = b""
        i = q
    size = [1 << (packets[0][0][28] & 15), 1 << (packets[0][0][28] >> 4)]
    bits = "".join("{:08b}".format(v)[::-1] for v in packets[2][0]); e = bits.rindex("1"); flags = []; modes = None      # the modes sit at the end of the setup header
    val = lambda t: int(t[::-1], 2)
    while e >= 41 and val(bits[e - 8:e]) < 64 and "1" not in bits[e - 40:e - 8]:
        flags.insert(0, int(bits[e - 41])); e -= 41
        if val(bits[e - 6:e]) + 1 == len(flags): modes = list(flags)
    w = (len(modes) - 1).bit_length(); at = 0; last = None; ends = {}
    for t, page, segs in packets[3:]:
        b = size[modes[t[0] >> 1 & (1 << w) - 1]]; at += (last + b) // 4 if last else 0; last = b; ends[page] = at
        if at >= n: break
    assert at >= n and all(pages[g][2] == v for g, v in ends.items() if g != page), "packet lengths do not match the pages"
    i, seg, _ = pages[page]; q = i + 27 + len(seg); h = bytearray(d[i:i + 27]); h[5] |= 4; h[6:14] = struct.pack("<q", n); h[22:26] = bytes(4); h[26] = segs
    out = h + seg[:segs] + d[q:q + sum(seg[:segs])]; out[22:26] = struct.pack("<I", ogg_crc(out)); p.write_bytes(d[:i] + out)
def encode(ids):
    """The encoder spoils the last few samples, which ticks at the loop point. So it gets PAD samples more, from the start of the loop, and they are cut off again.
    Into a temporary name first: a file that was cut short must never take the place of a good one."""
    jobs = [(str(Path(TMP) / Path(f).with_suffix(".wav")), str(Path(TMP) / f)) for id in ids for f in names(id) if f.endswith(".ogg")]
    if not jobs: return
    for w, o in jobs:
        Path(o).unlink(missing_ok=True); x = check.read(w); write(Path(o + ".pad.wav"), np.concatenate([x, x[..., :PAD]], -1), True)
    s = Path(TMP) / "encode.py"; s.write_text("import aud, json\nfor o in json.loads(%r):\n    x = aud.Sound.file(o + '.pad.wav'); aud.Sound.write(x, o, 44100, x.specs[1], aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 128000 if x.specs[1] == 2 else 88000)\n" % json.dumps([o for _, o in jobs]), "utf-8")
    p = subprocess.run([BLENDER, "--background", "--factory-startup", "--python", str(s)], capture_output=True, text=True)
    for w, o in jobs:
        o = Path(o); n = check.mono(check.read(w)).size; Path(str(o) + ".pad.wav").unlink(missing_ok=True)
        if not o.exists() or abs(ogg_seconds(o) - (n + PAD) / SR) > .001: print("FAILED to encode", o.name, (p.stdout + p.stderr)[-400:], flush=True); continue
        ogg_end(o, n); to = OUT / o.relative_to(TMP); to.parent.mkdir(parents=True, exist_ok=True); to.write_bytes(o.read_bytes()); print("encoded", to.name, "%.2f s" % (n / SR), flush=True)

def imports():
    """Godot would squeeze WAV files to QOA. That overshoots on bright clicks and clips them, and costs more to play in many layers. Keep them as they are."""
    for i in OUT.rglob("*.import"):
        if "valid=false" in i.read_text("utf-8"): i.unlink()       # Godot does not try a file again once it has failed
    for p in OUT.rglob("*.wav"):
        i = p.with_name(p.name + ".import"); s = i.read_text("utf-8") if i.exists() else '[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\ncompress/mode=0\n'; n = s.replace("compress/mode=2", "compress/mode=0").replace("compress/mode=1", "compress/mode=0")
        if n != s or not i.exists(): i.write_text(n, "utf-8", newline="\n")

def tables(levels=None):
    imports()
    t = {}
    for id, d in SOUNDS.items():
        e = dict(files=names(id), bus=d["bus"], db=d["db"], loop=d["loop"], pitch=d["pitch"], near=d["near"], far=d["far"], max_s=d["dur"][1], about=d["about"]); e.update(d["extra"]); 
        if id in EVENTS: e["place"] = True; e["events"] = EVENTS[id]
        t[id] = {k: v for k, v in e.items() if v not in ("", None) and not (k == "loop" and not v)}
    lines = ",\n".join("\t\t%s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in sorted(t.items())); TABLES.mkdir(exist_ok=True)
    (TABLES / "sounds.json").write_text('{\n\t"about": "Written by art/audio/build.py. near: full volume inside this many meters. far: silent beyond it. db: level in the mix. max_s: longest it may be.",\n\t"root": "res://assets/audio/",\n\t"sounds": {\n' + lines + "\n\t}\n}\n", "utf-8", newline="\n")
    p = TABLES / "engines.json"; old = json.loads(p.read_text("utf-8")) if p.exists() else {}; lv = {k: v for k, v in old.get("level", {}).items() if k in engine.JOBS}; lv.update(levels or {})
    for k in engine.JOBS:
        if k not in lv and (OUT / "engine" / f"{k}.wav").exists(): lv[k] = round(float(loudness(check.read(OUT / "engine" / f"{k}.wav"), 0)), 2)
    kinds = {}
    for id, j in engine.JOBS.items(): kinds.setdefault(j["kind"], {}).setdefault(j["layer"], []).append(j["rpm"])
    out = dict(about="Written by art/audio/build.py. Loops of whole engine cycles: engine/<kind>_<layer>_<rpm>.wav. level: how loud each file is, so the game can even them out.", idle={k: v["idle"] for k, v in engine.LAYOUTS.items()}, fire={k: list(v["fire"]) for k, v in engine.LAYOUTS.items()}, kinds={k: {l: sorted(b) for l, b in v.items()} for k, v in kinds.items()}, level=dict(sorted(lv.items())))
    p.write_text(json.dumps(out, indent="\t", ensure_ascii=False) + "\n", "utf-8", newline="\n")

def main(args):
    if "--check" in args: return measure(args)
    want = [a for a in args if not a.startswith("-")]; levels = {}
    ids = [k for k, d in SOUNDS.items() if not want or k in want or d["group"] in want]; cyc = [k for k, j in engine.JOBS.items() if not want or "cycle" in want or k in want or j["layer"] in want]
    if "--table" not in args:
        jobs = [("cycle", k, 0) for k in cyc] + [("s", k, i) for k in ids for i in range(len(names(k)))]; jobs = [j for j in jobs if "--new" not in args or not ((OUT / "engine" / f"{j[1]}.wav") if j[0] == "cycle" else OUT / names(j[1])[j[2]]).exists()]; ids = [k for k in ids if any(j[1] == k for j in jobs)]
        jobs.sort(key=lambda j: j[0] == "cycle" or SOUNDS[j[1]]["dur"][0] < 10); print(len(jobs), "files", flush=True)
        with Pool(int(os.environ.get("JOBS", 5))) as pool:
            for n, (a, b) in enumerate(pool.imap_unordered(one, jobs)):
                if isinstance(b, float): levels[a] = b
                if b is None: print(a, flush=True)
                if n % 60 == 0: print(n, a, flush=True)
        encode(ids)
    tables(levels)

def measure(args=()):
    """Every file against its target. Prints only what is off, and a summary."""
    bad = 0; total = 0; size = 0; rows = []
    for id, d in SOUNDS.items():
        for f in names(id):
            p = OUT / f; total += 1
            if not p.exists(): print("MISSING", f); bad += 1; continue
            size += p.stat().st_size
            if f.endswith(".ogg"):
                q = ogg_seconds(p)
                if not d["dur"][0] <= q <= d["dur"][1]: bad += 1; print("??", f, "length %.2f not in %s" % (q, d["dur"]))
                continue
            x = check.read(p); m = check.mono(x); s = len(m) / SR; c = check.centroid(x); w = []
            if not d["dur"][0] <= s <= d["dur"][1]: w.append("length %.2f not in %s" % (s, d["dur"]))
            if not d["cen"][0] <= c <= d["cen"][1]: w.append("centroid %d not in %s" % (c, d["cen"]))
            if np.abs(x).max() > .98: w.append("peak %.2f" % np.abs(x).max())
            if d["loop"] and check.seam(x) > 2.5: w.append("seam %.1f" % check.seam(x))
            if not d["loop"] and max(abs(m[0]), abs(m[-1])) > .002: w.append("ends not at zero")
            rows.append((id, s, c, check.attack(x), loudness(m, 0 if d["loop"] else .1), 20 * np.log10(np.abs(x).max())))
            if w: bad += 1; print("??", f, "; ".join(w))
    for id in engine.JOBS:
        p = OUT / "engine" / f"{id}.wav"; total += 1
        if not p.exists(): print("MISSING", id); bad += 1; continue
        size += p.stat().st_size; x = check.read(p)
        if check.seam(x) > 2.5 or np.abs(x).max() > .98: bad += 1; print("??", id, "seam %.1f peak %.2f" % (check.seam(x), np.abs(x).max()))
    print(f"{total} files, {size / 1e6:.1f} MB, {bad} off target"); return rows
if __name__ == "__main__": main(sys.argv[1:])
