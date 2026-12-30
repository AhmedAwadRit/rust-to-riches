"""Engines from their firing order.

Every loop holds whole four-stroke cycles at one engine speed. Events sit at their crank angle: spark at the cylinder's own top dead center, exhaust
valve 138 degrees later, a rod knock just after the spark, a lifter when its valve closes. The game plays every loop with its mix rate set so that
pitch 1.0 is 1000 rpm, so speeds crossfade and fault layers stay on their cylinder.

Exhaust: a pressure pulse per cylinder, through its own runner, the pipe with its reflections, a muffler and a tail. All filters are applied around
the loop, so there is no seam.
"""
from synth import *
from foley_tools import own, again, creak, rub, HUB, IRON, SHEET, EDGE
from foley_shop import FRAME, LATCH

BANDS = (700, 1200, 2000, 3500, 6000); CYCLES = {700: 12, 1200: 16, 2000: 28, 3500: 40, 6000: 64}
LAYOUTS = {
    "i2": dict(fire=(0, 360), run=(.34, .39), pipe=2.1, muff=760, box=.24, tail=.32, idle=950, cv=.10, bank=(0, 0), low=1.25, body=(260, 3400)),
    "i4": dict(fire=(0, 180, 360, 540), run=(.36, .43, .41, .35), pipe=3.4, muff=540, box=.38, tail=.45, idle=850, cv=.07, bank=(0,) * 4, low=1.0, body=(190, 2900)),
    "i6": dict(fire=(0, 120, 240, 360, 480, 600), run=(.36, .47, .38, .48, .37, .46), pipe=3.9, muff=500, box=.42, tail=.50, idle=750, cv=.05, bank=(0,) * 6, low=.92, body=(160, 2600)),
    # 1-8-4-3-6-5-7-2: each bank fires unevenly, and each bank has its own pipe. That is the burble.
    "v8": dict(fire=tuple(range(0, 720, 90)), run=(.34, .55, .42, .40, .48, .52, .36, .44), pipe=3.7, muff=430, box=.45, tail=.55, idle=680, cv=.13, bank=(0, 1, 1, 0, 1, 0, 0, 1), low=.85, body=(140, 2400)),
}
EVO = 138.0

class Cycle:
    def __init__(self, rpm, cycles=None): self.rpm = rpm; self.spc = 120 * SR // rpm; assert self.spc * rpm == 120 * SR; self.c = cycles or CYCLES[rpm]; self.n = self.spc * self.c
    def when(self, deg, cyc): return ((cyc * 720 + deg) / (6 * self.rpm)) % (self.n / SR)
    def train(self, deg, amp, width=None):
        """Pulses at crank angles. deg and amp: arrays cycles x events. Wraps."""
        x = np.zeros(self.n); cyc = np.arange(self.c)[:, None]; t = ((cyc * 720 + deg) / 720 * self.spc) % self.n; a = np.broadcast_to(amp, t.shape).ravel(); t = t.ravel(); i = t.astype(int); f = t - i
        if width is None: np.add.at(x, i % self.n, a * (1 - f)); np.add.at(x, (i + 1) % self.n, a * f); return x
        m = max(3, int(width * SR * 2) + 1); w = np.hanning(m + 2)[1:-1]; w /= w.sum()
        for k in range(m): np.add.at(x, (i + k) % self.n, a * w[k])
        return x
    def phase(self): return np.arange(self.n) / self.spc * 720 % 720
    @property
    def f(self): return np.fft.rfftfreq(self.n, 1 / SR)
def through(x, H): return np.fft.irfft(np.fft.rfft(x) * H, len(x))
def ring(x, body): return around(body, x, 2 if len(x) > SR else 3)

def pulse_spectrum(C, load):
    """Blowdown spike, then the piston pushing the rest out."""
    n = C.n; t = np.arange(n) / SR; tb = 13 / (6 * C.rpm) * .5 + .00030 - .00020 * load; b = t / tb * np.exp(1 - t / tb); b /= b.sum(); d0, dw = 36 / (6 * C.rpm), 185 / (6 * C.rpm); u = (t - d0) / dw; d = np.where((u > 0) & (u < 1), .5 - .5 * np.cos(TAU * u), 0); d /= d.sum()
    return np.fft.rfft(b * (.55 + .45 * load) + d * (.42 - .1 * load))
def pipes(C, L, k, load, bank=0):
    f = C.f; w = TAU * f; c = 480 + 60 * load; j = 1j; T = L["pipe"] * (1.13 if bank else 1) / c; R = (.60 - .30 * load) * np.exp(-f / 1700); H = np.exp(-j * w * L["run"][k] / c) / (1 + .35 * np.exp(-f / 2600) * np.exp(-2 * j * w * L["run"][k] / c))
    H = H * np.exp(-j * w * T) / (1 + R * np.exp(-2 * j * w * T)); fm = L["muff"] * (1 + .55 * load); kl = w * L["box"] / 430; box = 1 / (np.cos(kl) + .5j * (3.2 - 1.0 * load) * np.sin(kl)); bright = (1 + load * j * f / 380) / (1 + load * j * f / 2600); low = 1 / (1 + j * f / fm) ** 2; H = H * bright * (.80 * low * box + (.10 + .38 * load) / (1 + j * f / 4200))
    Tt = L["tail"] / 430; return H / (1 + .45 * np.exp(-f / 2200) * np.exp(-2 * j * w * Tt)) * (j * f / 160) / (1 + j * f / (55 * L["low"])) ** 1.0

def events(C, L, r, load, sick=None):
    """How hard each cylinder fires, cycle by cycle. sick: None, 'miss' (plugs: comes and goes) or 'one' (a burnt valve: always the same one)."""
    k = len(L["fire"]); own_ = own("cyl%d" % k).uniform(.90, 1.08, k); cv = L["cv"] * (1.0 if C.rpm < 1000 else .6) * (1 - .55 * load); a = own_ * (1 + cv * r.standard_normal((C.c, k)))
    late = np.zeros((C.c, k))
    if load < .5 and C.rpm >= 2000: a = a * .42 * (1 + .30 * r.standard_normal((C.c, k)))       # overrun: closed throttle, mostly pumping
    if load < .5 and 2000 <= C.rpm <= 3500: pop = r.random((C.c, k)) < .035; a[pop] *= 3.6; late[pop] = r.uniform(10, 60, pop.sum())
    if sick == "miss":
        dead = r.random((C.c, k)) < .06; dead[:, 1 % k] |= r.random(C.c) < .70; after = np.roll(dead.ravel(), 1).reshape(dead.shape); a[after] *= 1.12; a[dead] *= .10; bang = dead & (r.random((C.c, k)) < .10); a[bang] = 1.7; late[bang] = r.uniform(60, 120, bang.sum())
    elif sick == "one": a[:, 1 % k] = own_[1 % k] * .16 * (1 + .1 * r.standard_normal(C.c))
    return a.clip(.02), late

def exhaust(kind, rpm, load, sick=None, seed=1):
    L = LAYOUTS[kind]; C = Cycle(rpm); r = np.random.default_rng(seed + rpm + int(load * 10)); a, late = events(C, L, r, load, sick); deg = np.array(L["fire"], float)[None, :] + EVO + late + r.normal(0, 1.6 if rpm < 1000 else .8, a.shape); P = pulse_spectrum(C, load); Y = 0; flow = np.zeros(C.n)
    for k in range(len(L["fire"])):
        tr = C.train(deg[:, k:k + 1], a[:, k:k + 1]); q = np.fft.irfft(np.fft.rfft(tr) * P, C.n) * C.spc / 60; q = q + (.12 + .45 * load) * q * np.abs(q); b = L["bank"][k]; Y = Y + np.fft.rfft(q) * pipes(C, L, k, load, b) * (.62 if b else 1); flow += q
    y = np.fft.irfft(Y, C.n); y /= y.std(); flow = np.abs(flow) / flow.std()
    gas = shape(r.standard_normal(C.n), lambda f: band(f, 260, 3800) + .3 * band(f, 3000, 9000)) * flow ** 1.3; gas = through(gas, np.exp(-1j * TAU * C.f * L["pipe"] / 480)); gas /= gas.std(); y = y + gas * (.20 + .18 * load + (.10 if load < .5 and rpm >= 2000 else 0))
    if sick == "one": k = 1 % len(L["fire"]); ph = (C.phase() - L["fire"][k] + 75) % 720; y = y + .55 * unit(shape(r.standard_normal(C.n), lambda f: band(f, 300, 3000)) * np.where(ph < 80, np.sin(np.pi * ph / 80), 0), 3) * (.6 if rpm < 1500 else .3)
    return np.tanh(y * .42) if load > .5 else np.tanh(y * .30)

def bay(kind, rpm, load, seed=2):
    """What you hear with the hood up: combustion through the block, valve gear, intake, belts and fan."""
    L = LAYOUTS[kind]; C = Cycle(rpm); r = np.random.default_rng(seed + rpm + int(load * 10)); k = len(L["fire"]); fire = np.array(L["fire"], float)[None, :]; a, _ = events(C, L, r, .6 if load < .5 else 1.0)
    block = lump(*L["body"], 30, own("block" + kind), .06, .03, .25, .5); top = lump(1500, 7500, 20, own("top" + kind), .03, .02, .1, .2); y = ring(C.train(fire + 9 + r.normal(0, 1, a.shape), a, .00055 if load < .5 else .00038), block); y /= y.std(); y *= .8 + .5 * load
    va = own("valves" + kind).uniform(.3, 1, (1, 2 * k)) * r.uniform(.7, 1.2, (C.c, 2 * k)); vd = np.concatenate([fire + 372, fire + 590], 1) + r.normal(0, 1.0, va.shape); v = ring(C.train(vd, va, .00009), top); y += .42 * v / v.std() * (1 if load < .5 else .7)
    ph = C.phase(); suck = sum(np.where(((ph - q + 720 - 350) % 720) < 200, np.sin(np.pi * ((ph - q + 720 - 350) % 720) / 200), 0) for q in L["fire"]); box = Body([88 / L["low"] ** .5, 172, 265, 410, 640], [.012, .010, .008, .006, .005], [.45, .8, .8, .6, .45]); i = ring(np.diff(np.r_[suck[-1], suck]), box); hiss = shape(r.standard_normal(C.n), lambda f: band(f, 500, 4200)) * (.35 + suck / suck.max())
    y += (.15 + 1.15 * load) * i / (i.std() + 1e-9) + (.16 + .50 * load) * hiss / hiss.std(); turn = np.arange(C.n) / C.spc; rot = sum(g * np.sin(TAU * o * turn + p) for o, g, p in ((5, .5, 0), (26, .20, 1), (38, .16, 2), (62, .10, 3), (77, .06, 1))) * (1 + .2 * wander(C.n, r, 4)); fan = shape(r.standard_normal(C.n), lambda f: band(f, 180, 2600)) * (1 + .3 * np.sin(TAU * 10 * turn)); return np.tanh((y + .22 * rot + .30 * fan / fan.std()) * .30)

# ---------- faults, each a layer of its own ----------

def knock(rpm):
    """A rod bearing: heavy, low, from the sump. Hardest just after its own cylinder fires, once more lightly half a cycle later."""
    C = Cycle(rpm); r = np.random.default_rng(rpm); b = lump(150, 430, 9, own("sump"), .075, .035, .1, .5) + lump(560, 2100, 14, own("rod"), .05, .02, .15, .3).scale(gain=1.1); slap = .0036 * 6 * rpm if rpm < 1500 else 20
    d = np.array([[13, 13 + slap, 371, 371 + slap * .8]]) + r.normal(0, 1.2, (C.c, 4)); a = np.array([[1, .34, .30, .10]]) * r.uniform(.8, 1.1, (C.c, 4)); return ring(C.train(d, a, .00042), b) + .16 * ring(C.train(d[:, :1], a[:, :1], .00012), EDGE)
def tick(kind, rpm):
    """Lifters with too much room: small, hard, high, several to the cycle, at half engine speed."""
    C = Cycle(rpm); r = np.random.default_rng(rpm + 7); f = LAYOUTS[kind]["fire"]; k = len(f); q = own("lift" + kind); n = {2: 2, 4: 3, 6: 4, 8: 5}[k]; pick = np.sort(q.choice(np.concatenate([np.array(f) + 372, np.array(f) + 590]) % 720, n, False)); d = pick[None, :] + r.normal(0, .8, (C.c, n)); a = q.uniform(.55, 1, (1, n)) * r.uniform(.85, 1.1, (C.c, n))
    b = lump(2300, 9800, 22, own("cover"), .012, .010, 0, .1) + lump(950, 2300, 6, own("cover2"), .04, .008, 0, .2).scale(gain=.4); return ring(C.train(d, a, .00005), b) + .35 * ring(C.train(d + .0011 * 6 * rpm, a * .5, .00005), b)
def leak(rpm):
    """A cracked manifold at cylinder one: a tick made of gas, not of metal, with a puff behind it. When its exhaust valve opens."""
    C = Cycle(rpm); r = np.random.default_rng(rpm + 9); s = min(1.0, 1400 / rpm); a = r.uniform(.8, 1.1, (C.c, 1)); tr = C.train(np.full((C.c, 1), EVO + 3.0) + r.normal(0, .8, (C.c, 1)), a); t = np.arange(C.n) / SR
    def burst(tau, at_, lo, hi): e = np.minimum(1, t / at_) * np.exp(-t / tau); return shape(r.standard_normal(C.n), lambda f: band(f, lo, hi)) * np.fft.irfft(np.fft.rfft(tr) * np.fft.rfft(e), C.n)
    return 1.0 * unit(burst(.0030 * s + .0006, .0002, 1500, 10500)) + .60 * unit(burst(.0095 * s + .001, .0010, 240, 1100))
def blowing(kind, rpm):
    """A hole halfway along: every cylinder, unmuffled, with tearing gas on top."""
    L = LAYOUTS[kind]; C = Cycle(rpm); r = np.random.default_rng(rpm + 11); a, _ = events(C, L, r, .55); fire = np.array(L["fire"], float)[None, :] + EVO; P = pulse_spectrum(C, .7); q = np.fft.irfft(np.fft.rfft(C.train(fire + 25, a)) * P, C.n); f = C.f; w = TAU * f; T = L["pipe"] * .45 / 480
    H = (1j * f / 220) / (1 + 1j * f / 90) / (1 + .5 * np.exp(-f / 3500) * np.exp(-2j * w * T)) / (1 + 1j * f / 2600); y = through(q, H); y /= y.std(); e = (q / q.max()).clip(0) ** 1.2; g = shape(r.standard_normal(C.n), lambda v: band(v, 320, 5200)) * e; return np.tanh((y + 1.0 * g / g.std()) * .35)
def shield(kind, rpm):
    """A loose heat shield: thin tin, buzzing against its bolts. No rhythm of its own, no weight, and gone when the revs change."""
    L = LAYOUTS[kind]; C = Cycle(rpm); r = np.random.default_rng(rpm + 13); k = len(L["fire"]); m = 7; gap = 720 / k; d = np.concatenate([np.array(L["fire"], float)[None, :] + 20 + gap * u for u in (.0, .09, .17, .28, .40, .55, .72)], 1) + r.uniform(-.05, .05, (C.c, k * m)) * gap; a = np.repeat([1, .8, .9, .6, .55, .4, .3], k)[None, :] * r.uniform(0, 1, (C.c, k * m)) ** 1.4 * np.repeat(r.uniform(.2, 1, (C.c, k)), m, 0).reshape(C.c, -1)[:, :k * m]
    tin = panel(.34, .19, .0009, own("tin"), .014, 70, 9500, low=900, most=.05, tilt=-.35); return ring(C.train(d, a, .00008), tin)
def pump(rpm):
    """A dry water pump bearing: a grumble that turns with the pulley."""
    C = Cycle(rpm); r = np.random.default_rng(rpm + 17); th = np.arange(C.n) / C.spc * 2.5; g = (.25 + np.clip(np.sin(TAU * th), 0, 1) ** 1.5 + .4 * np.clip(np.sin(TAU * th * 3 + 1), 0, 1) ** 3); y = shape(r.standard_normal(C.n), lambda f: band(f, 380, 2100)) * g; return y / y.std() + .8 * unit(ring(grit(C.n, 700, r, g, .00015), lump(700, 3200, 12, own("pump"), .04)), 2)

def cranked(kind, rpm, revs, dip, seed):
    """The starter hauls the engine over: it slows into every compression and hurries out of it."""
    L = LAYOUTS[kind]; r = np.random.default_rng(seed); th = np.linspace(0, 360 * revs, 720 * revs, False); near = np.zeros(len(th))
    for q in L["fire"]: d = (q - th % 720 + 720) % 720; near = np.maximum(near, np.where(d < 95, np.sin(np.pi * (1 - d / 95)) ** 1.0 * (1 - d / 190), 0))
    speed = 6 * rpm * (1 - dip * near) / (1 - dip * near.mean()); t = np.cumsum(.5 / speed); n = int(t[-1] * SR); s = np.arange(n) / SR; ang = np.interp(s * t[-1] / (n / SR), np.r_[0, t], np.r_[th, 360 * revs]); load = np.interp(ang, th, near); rev = ang / 360; n_ev = lambda deg: s[np.clip(np.searchsorted(ang, deg), 0, n - 1)]
    gear = sum(a * np.sin(TAU * o * rev + p) for o, a, p in ((110, .9, 0), (220, .55, 1), (330, .42, 2), (440, .25, .3), (550, .15, 2), (13, .35, 0), (26, .25, 1), (312, .18, 1), (624, .08, 0))); gear = np.tanh(gear * (.8 + 1.0 * load)) * (.55 + .60 * load); brush = shape(r.standard_normal(n), lambda f: band(f, 600, 4500)) * (.4 + load)
    fires = [q + 720 * c for c in range(revs // 2) for q in L["fire"]]; tdc = [n_ev(q) for q in fires]; th_ = around(HUB.scale(.7) + FRAME, hits(n, tdc, r.uniform(.7, 1, len(tdc)), .0030)); val = around(IRON, hits(n, [n_ev((q + 372) % (360 * revs)) for q in fires], r.uniform(.4, 1, len(fires)), .0002)); puff = np.zeros(n)
    for q in fires: i = (int(n_ev((q + EVO) % (360 * revs)) * SR) + np.arange(n_(.09))) % n; puff[i] += swell(.09, .02, .06)
    puff = shape(r.standard_normal(n), lambda f: band(f, 90, 700)) * puff; return .50 * gear + .30 * brush / brush.std() * .4 + .45 * th_ / (th_.std() + 1e-9) * .5 + .10 * val / (val.std() + 1e-9) + .16 * puff / (puff.std() + 1e-9)

JOBS = {}
def job(kind, layer, rpm, fn): JOBS[f"{kind}_{layer}_{rpm}"] = dict(kind=kind, layer=layer, rpm=rpm, fn=fn)
for K_ in LAYOUTS:
    for b in BANDS:
        for lay, ld in (("exh_lo", 0.0), ("exh_hi", 1.0)): job(K_, lay, b, lambda K_=K_, b=b, ld=ld: exhaust(K_, b, ld))
        if b in (700, 2000, 6000):
            for lay, ld in (("bay_lo", 0.0), ("bay_hi", 1.0)): job(K_, lay, b, lambda K_=K_, b=b, ld=ld: bay(K_, b, ld))
        if b < 6000:
            for s_ in ("miss", "one"):
                for lay, ld in ((s_ + "_lo", 0.0), (s_ + "_hi", 1.0)): job(K_, lay, b, lambda K_=K_, b=b, ld=ld, s_=s_: exhaust(K_, b, ld, s_))
        if b in (700, 2000, 3500): job(K_, "tick", b, lambda K_=K_, b=b: tick(K_, b)); job(K_, "blow", b, lambda K_=K_, b=b: blowing(K_, b)); job(K_, "shield", b, lambda K_=K_, b=b: shield(K_, b))
    job(K_, "crank", 220, lambda K_=K_: cranked(K_, 220, 8, {"i2": .55, "i4": .34, "i6": .24, "v8": .20}[K_], 3)); job(K_, "crank_slow", 85, lambda K_=K_: cranked(K_, 85, 4, {"i2": .85, "i4": .72, "i6": .60, "v8": .55}[K_], 4))
for b in (700, 1200, 2000, 3500): job("any", "knock", b, lambda b=b: knock(b))
for b in (700, 2000, 3500): job("any", "leak", b, lambda b=b: leak(b)); job("any", "pump", b, lambda b=b: pump(b))

# ---------- what is not tied to the cycle, and single events ----------

E_ = dict(bus="Engines", group="engine", near=4, far=60)
@snd("belt_squeal", db=-9, loop=True, dur=(2, 5), cen=(2000, 6500), about="Rubber slipping on steel. Unsteady, with a sore edge.", **E_)
def _(r, i):
    s = 3.0; n = n_(s); f = 2380 * (1 + .018 * wander(n, r, 3) + .010 * wander(n, r, 22)); ph = np.cumsum(f) / SR; ph *= round(ph[-1]) / ph[-1]; am = (.55 + .45 * np.sin(TAU * 9 * np.arange(n) / SR)) * (1 + .45 * wander(n, r, 14)).clip(0)
    y = sum(a * np.sin(TAU * k * ph + p) for k, a, p in ((1, 1, 0), (2, .62, 1), (3, .45, 2), (4, .22, 0), (5, .12, 1))); return y * am + .35 * shape(r.standard_normal(n), lambda q: band(q, 1900, 5200)) * am
@snd("vacuum_hiss", db=-14, loop=True, dur=(2, 5), cen=(3500, 9500), about="Air pulled through a split hose.", **E_)
def _(r, i): s = 3.0; n = n_(s); return shape(r.standard_normal(n), lambda f: band(f, 2600, 11000) + 2.2 * np.exp(-(np.log2(np.maximum(f, 1) / 4100) / .12) ** 2)) * (1 + .15 * wander(n, r, 8))
@snd("starter_engage", n=3, db=-6, dur=(.04, .4), cen=(400, 5000), **E_)
def _(r, i): return put(.3, (LATCH.scale(.8)(hits(.2, 0, 1, .0003)) + HUB(hits(.2, 0, 1, .0012)), 0, 1), (IRON(hits(.15, [0, .007, .015], [1, .6, .3], .0003)), .022, .9))
@snd("starter_release", n=2, db=-13, dur=(.2, 1.1), cen=(300, 4500), about="The pinion lets go and the motor runs down.", **E_)
def _(r, i): s = .7; f = 2600 * np.exp(-np.arange(n_(s)) / SR / .20) + 60; ph = np.cumsum(f) / SR; return (np.sin(TAU * ph) * .4 + .5 * np.sin(TAU * ph / 6.2) + .3 * np.sin(TAU * ph / 2.1) + .5 * bp(r.standard_normal(n_(s)), 500, 3500)) * decay(s, .16, .003) + IRON(hits(s, 0, 1, .0004)) * 1.2
@snd("starter_click", n=3, db=-12, dur=(.03, .5), cen=(500, 5000), about="Only the solenoid. The battery has nothing left.", **E_)
def _(r, i): return LATCH.scale(.8)(hits(.3, [0, .012], [1, .3], .0003)) + HUB(hits(.3, 0, 1, .001)) * .8
@snd("starter_grind", n=3, db=-8, dur=(.25, 1.0), cen=(900, 5500), about="A worn pinion skating over the ring gear.", **E_)
def _(r, i): s = .55; return creak(r, s, 210, 330, IRON.scale(1.2) + EDGE, .5, 1, .25, .00012) * swell(s, .02, .12) + .1 * rub(s, [1, 1, .6, 0], r, 1500, 7000, .7, 250)
def rundown(kind, r):
    """Ignition off: the last few compressions, slower each time, and the engine rocks back on its mounts."""
    t = np.cumsum(np.array([.055, .065, .08, .105, .15])) * (1.3 if kind == "i2" else 1); a = np.array([.6, .6, .7, .8, 1]); s = 1.0; x = hits(s, t, a, .004); return (HUB.scale(.6) + FRAME)(x) * .9 + HUB(hits(s, t, a, .0012)) * .8 + IRON(hits(s, t + .012, a * .5, .0005)) * .9 + put(s, *[(bp(r.standard_normal(n_(.1)), 90, 800) * swell(.1, .02, .07), q, .12) for q in t]) + FRAME.scale(.8)(hits(s, t[-1] + .10, .8, .006)) + .02 * rub(s, [1, .5, .2, 0, 0], r, 300, 2500)
@snd("engine_stop", n=3, db=-9, dur=(.35, 1.2), cen=(80, 1800), **E_)
def _(r, i): return rundown("i4", r)
@snd("engine_stall", n=3, db=-8, dur=(.4, 1.5), cen=(70, 1800), about="It shudders, bucks once and dies.", **E_)
def _(r, i): y = rundown("i2", r); return y + (FRAME.scale(.7) + LATCH.scale(.5, .3))(hits(len(y) / SR, [.12, .33, .56], [.7, 1, .6], .005)) * 1.3
@snd("backfire", n=3, db=-3, dur=(.1, .9), cen=(120, 3000), about="A miss that lights in the pipe.", **{**E_, "far": 140})
def _(r, i): s = .4; b = Body([88, 142, 235, 390, 610, 940], [.05, .04, .03, .02, .015, .01], [1, 1, .8, .6, .5, .4]); return room(b(hits(s, 0, 1, .0008)) * 1.6 + 1.0 * lp(r.standard_normal(n_(s)), 3500) * decay(s, .016, .0003), r, .3, .7, 2500, .5)

V_ = dict(bus="Engines", group="drive", near=3, far=50)
WHEEL = 7.9    # turns a second at 15 m/s, the speed these loops are made at
@snd("road_loop", db=-15, loop=True, dur=(3, 7), cen=(120, 1500), about="Healthy tires on tarmac at 15 m/s.", **V_)
def _(r, i): s = 4.0; n = n_(s); return shape(r.standard_normal(n), lambda f: np.maximum(f, 40) ** -.6 * band(f, 55, 2200)) * (1 + .15 * wander(n, r, 5))
@snd("bearing_loop", db=-12, loop=True, dur=(2, 5), cen=(120, 900), about="A dry wheel bearing: a growl that turns with the wheel.", **V_)
def _(r, i):
    k = 24; s = k / WHEEL; n = n_(s); u = np.arange(n) / n * k; g = (1 + .55 * np.sin(TAU * u * 4)) * (1 + .5 * np.sin(TAU * u)) * .5; b = Body([112, 168, 243, 331, 455, 690], [.02, .016, .012, .009, .007, .005], [1, 1, .9, .7, .45, .25]); y = around(b, shape(r.standard_normal(n), lambda f: band(f, 60, 1600)) * g ** 1.5) ; return y / y.std() + .5 * sum(a * np.sin(TAU * o * u + o) for o, a in ((12, 1), (24, .7), (36, .4))) * (.6 + .4 * np.sin(TAU * u))
@snd("tire_hum_loop", db=-14, loop=True, dur=(2, 5), cen=(150, 1200), about="Bald and cupped tires: a howl, smoother and higher than a bearing.", **V_)
def _(r, i): k = 24; s = k / WHEEL; n = n_(s); u = np.arange(n) / n * k; y = shape(r.standard_normal(n), lambda f: band(f, 260, 1300)); return .7 * y / y.std() + sum(a * np.sin(TAU * o * u + .6 * np.sin(TAU * u) + o) for o, a in ((31, .8), (62, .8), (93, .5), (124, .25))) * (1 + .15 * wander(n, r, 3))
@snd("brake_loop", db=-20, loop=True, dur=(1, 5), cen=(600, 5000), about="Pads on a flat rotor.", **V_)
def _(r, i): k = 16; s = k / WHEEL; n = n_(s); u = np.arange(n) / n * k; return shape(r.standard_normal(n), lambda f: band(f, 500, 4200)) * (1 + .12 * np.sin(TAU * u))
@snd("judder_loop", db=-8, loop=True, dur=(1, 5), cen=(60, 1800), about="A warped rotor: the car shakes once or twice a turn.", **V_)
def _(r, i):
    k = 16; s = k / WHEEL; n = n_(s); u = np.arange(n) / n * k; g = np.clip(np.sin(TAU * u), 0, 1) ** 2 + .55 * np.clip(np.sin(TAU * u * 2 + 1), 0, 1) ** 3; t = np.arange(k) / WHEEL + .02; th = around(FRAME.scale(.75) + HUB.scale(.6, .7), hits(n, np.r_[t, t + .063], np.r_[np.ones(k), np.full(k, .5)] * r.uniform(.85, 1.1, 2 * k), .005))
    rubx = shape(r.standard_normal(n), lambda f: band(f, 300, 3200)) * g; gr = around(lambda x: FRAME.scale(2)(x), stickslip(n, 145, r, .15, .0008)) * g; return 1.0 * th / th.std() + .45 * rubx / rubx.std() + .5 * gr / (gr.std() + 1e-9)
@snd("brake_squeal", n=3, db=-13, dur=(.5, 1.8), cen=(1500, 7000), pitch=.05, **V_)
def _(r, i): s = r.uniform(.8, 1.2); return squeal(s, ramp(s, (0, 2150), (s * .7, 2250), (s, 1900)), r, .35, (1, .3, .35, .15), .004, 9) * swell(s, .12, .25) + .06 * r.standard_normal(n_(s)) * swell(s, .1, .2)
@snd("bump", n=5, db=-10, dur=(.1, .6), cen=(60, 900), about="A pothole with everything tight: tire and spring, no metal.", **V_)
def _(r, i): t = np.arange(n_(.4)) / SR; return FRAME.scale(.8)(hits(.4, [0, .10], [1, .45], .006)) * 1.0 + .5 * lp(r.standard_normal(n_(.4)), 500) * decay(.4, .03, .004) + HUB(hits(.4, [0, .10], [1, .4], .0016)) * .9 + .30 * bp(r.standard_normal(n_(.4)), 400, 2000) * decay(.4, .018, .003)
@snd("clonk", n=5, db=-6, dur=(.1, .6), cen=(150, 2200), about="Worn bushings: steel meets steel, twice.", **V_)
def _(r, i): f = hits(.45, [0, r.uniform(.045, .07), r.uniform(.12, .16)], [1, .75, .25], [.0009, .0008, .0008]); b = lump(170, 1500, 18, own("arm"), .035, .06, .1, .35); return again(b, r)(f) * 1.6 + again(IRON, r)(f) * .6 + FRAME(hits(.45, 0, 1, .004)) * .8
@snd("horn", n=3, db=-3, dur=(.3, .9), cen=(900, 3600), about="Two electric disc horns a third apart. In each a magnet slaps a steel plate at every beat.", **V_)
def _(r, i):
    s = .52; out = np.zeros(n_(s + .1)); t = secs(out); gate = ramp(s + .1, (0, 0), (.012, .8), (.05, 1), (s, 1), (s + .035, 0))
    for f, plate in ((402 * r.uniform(.995, 1.005), 2300), (506 * r.uniform(.995, 1.005), 2750)):
        ph = np.cumsum(f * (1 - .05 * np.exp(-t / .018)) * (1 + .002 * wander(s + .1, r, 9))) / SR; beat = np.diff(np.floor(ph), prepend=0) > 0; slap = beat * (1 + .06 * r.standard_normal(len(t)))
        disc = lump(plate * .8, plate * 1.5, 7, own("horn%d" % plate), .02, .004, .1, .12); y = unit(np.tanh(2.2 * np.sin(2 * np.pi * ph) + .5)) * .20 + unit(disc(slap * gate)) * .90; out += y * gate
    return out
@snd("shock_bounce", n=3, db=-14, dur=(.4, 1.6), cen=(120, 2800), about="Nothing damps it: the spring squeaks and the body comes back again.", **V_)
def _(r, i): return put(1.4, *[(put(.3, (FRAME.scale(.8)(hits(.3, 0, 1, .007)), 0, 1.2), (creak(r, .22, 130 + 20 * j, 210, LATCH.scale(.4, .7) + FRAME.scale(2.5), .15, .25, .2, .0003), 0, .5), (rub(.25, [0, 1, 0], r, 250, 1500), 0, .05)), .02 + j * .40, .72 ** j) for j in range(3)])
@snd("gear_crunch", n=5, db=-5, dur=(.2, .9), cen=(500, 4500), about="Teeth that will not meet.", **V_)
def _(r, i):
    s = r.uniform(.30, .46); box = lump(260, 1200, 12, own("box"), .06, .03, .1, .3) + lump(1100, 5200, 18, own("teeth"), .03, .02, .1, .12); y = creak(r, s, r.uniform(170, 210), r.uniform(85, 115), again(box, r), .9, 1, .22, .00022) * (1 + .35 * wander(s, r, 30)).clip(.1) * ramp(s, (0, .5), (.03, 1), (s * .8, .9), (s, .2)); return put(s + .3, (y, 0, 1), (HUB(hits(.25, 0, 1, .001)) * 1.4 + IRON(hits(.25, 0, 1, .0004)) * .8, s, 1))
