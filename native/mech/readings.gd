class_name Readings
extends RefCounted
## What instruments show on this car. Pure numbers, no nodes, no randf(): the same car always reads the same.
## Every fault a check can settle has its own fingerprint here, and `verdict` reads the numbers back into faults. The tests hold the two against
## each other for every fault, so what the player reads and what the rules say cannot drift apart. The numbers are in docs/MECHANICAL_SYSTEMS.md.

const CYLINDERS := {"i2": 2, "i4": 4, "i6": 6, "v8": 8}
const GOOD := {"rest": [12.4, 12.8], "crank": [9.6, 11.2], "charge": [13.8, 14.5], "fuse": [12.2, 12.8], "loom": [12.2, 12.8], "compression": [145.0, 185.0],
	"mixture": [14.0, 15.4], "vacuum": [17.0, 21.0], "temp": [82.0, 95.0], "spark": [8.0, 13.0], "pressure": [14.0, 15.5], "toe": [0.0, 2.0], "frame": [-1.5, 1.5]}
const HOT := 118.0 ## where the temperature trace stops climbing on a stuck thermostat, degrees C

var car := {}
var faults: Array = []
var seed_value := 1

static func of(car_: Dictionary) -> Readings:
	var r := Readings.new()
	r.car = car_
	r.seed_value = int(car_.get("seed", 1))
	var s: Variant = car_.get("signs", {})
	r.faults = (s as Dictionary).keys() if s is Dictionary else (s as Array).duplicate()
	return r

func has(f: String) -> bool:
	return faults.has(f)

## 0 to 1, always the same for this car and this word.
func roll(key: String) -> float:
	var h := 2166136261
	for b in key.to_utf8_buffer():
		h = ((h ^ b) * 16777619) & 0xffffffff
	h = (h ^ seed_value) & 0xffffffff
	h = (h + 0x6d2b79f5) & 0xffffffff
	h = ((h ^ (h >> 15)) * (h | 1)) & 0xffffffff
	h = (h ^ (h + (((h ^ (h >> 7)) * (h | 61)) & 0xffffffff))) & 0xffffffff
	return float((h ^ (h >> 14)) & 0xffffffff) / 4294967296.0

func between(key: String, a: float, b: float) -> float:
	return lerpf(a, b, roll(key))

func layout() -> String:
	return SimModels.MODELS.get(car.get("model", ""), {}).get("engine", "i4")

func cylinders() -> int:
	return CYLINDERS.get(layout(), 4)

# ---------- the front wheels ----------

## How far a front wheel stands out of line, as toe-in in millimeters. One of them is worse: that is the edge its tire loses.
func toe(wheel: String) -> float:
	var first := roll("toe side") < 0.5
	if has("bentFrame"):
		return between("toe bent", 8.5, 10.5) if wheel == "fr" else between("toe fl", 0.6, 1.5)
	if has("alignment"):
		return between("toe worse", 5.5, 8.5) if (wheel == "fl") == first else between("toe other", -4.5, -2.0)
	return between("toe " + wheel, 0.6, 1.5)

## Where the thread of its tie rod ends before the wheel stands straight, or INF. Only a frame that is bent takes it that far.
func thread(wheel: String) -> float:
	return between("thread", 4.0, 5.5) if has("bentFrame") and wheel == "fr" else INF

## Millimeters the right frame rail has been pushed back, against the left one.
func bend() -> float:
	return between("bend", 8.0, 10.0) if has("bentFrame") else between("bend", -0.4, 0.8)

# ---------- multimeter ----------

## Volts at a place. where: battery, starter, alternator, fuse_in, fuse_out, loom, ground. state: off, crank, run.
## The loom's number is what gets through at its worst; `flicker` says how much more it is at its best.
func volts(where: String, state := "off") -> float:
	var rest := between("rest", 12.5, 12.75)
	if has("battery"):
		rest = between("rest", 11.1, 11.75)
	elif has("alternator"):
		rest = between("rest", 12.0, 12.25) # it has been living off the battery
	var crank := between("crank", 10.2, 10.9)
	if has("battery"):
		crank = between("crank", 6.9, 8.4)
	elif has("alternator"):
		crank = between("crank", 9.7, 10.1)
	if has("starter"):
		crank = rest - between("grind", 0.5, 0.9) # all the volts get there, and the motor does nothing with them
	var run := between("run", 14.0, 14.35)
	if has("alternator"):
		run = minf(rest, 12.2) - 0.1
	var here := rest if state == "off" else crank if state == "crank" else run
	match where:
		"ground":
			return 0.0
		"starter":
			return 0.0 if state != "crank" else here - 0.3
		"alternator":
			return here + (0.1 if state == "run" and not has("alternator") else 0.0)
		"fuse_in":
			return here - 0.05
		"fuse_out":
			return 0.0 if has("fuse") else here - 0.06
		"loom":
			return between("loom", 5.2, 7.8) if has("loom") else here - 0.12
	return here

func flicker() -> float:
	return between("flick", 2.4, 4.0) if has("loom") else 0.0

# ---------- compression ----------

## psi per cylinder: [{dry, wet, slow}]. wet is with a spoonful of oil in the hole. slow is how many strokes the needle needs, from 1 upward.
func compression() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var n := cylinders()
	var level := between("comp", 160.0, 174.0)
	for i in n:
		var p := level + (roll("comp%d" % i) - 0.5) * 9.0
		out.append({"dry": p, "wet": p + 4.0 + 4.0 * roll("wet%d" % i), "slow": 2.0})
	if has("valveSeals"): # oil on top of the piston seals it a little too well
		for c in out:
			c.dry += 6.0
			c.wet = c.dry + 3.0
	if has("rings"):
		var worst := int(roll("ringcyl") * n)
		for i in n:
			var share := 1.0 if i == worst else 0.55 + 0.3 * roll("ring%d" % i)
			out[i].dry -= share * between("ringloss", 62.0, 76.0)
			out[i].wet = out[i].dry + share * between("ringoil", 40.0, 52.0)
			out[i].slow = 4.5
	if has("headGasket"):
		var a := gasket_pair()
		var low := between("gasket", 78.0, 100.0)
		for k in 2:
			var c := out[a[k]]
			c.dry = low + k * 3.0
			c.wet = c.dry + 3.0 + 3.0 * roll("gwet%d" % k)
	if has("burntValve"):
		var c := out[burnt_cylinder()]
		c.dry = minf(c.dry, between("burnt", 34.0, 58.0))
		c.wet = c.dry + 2.0 + 3.0 * roll("bwet")
		c.slow = 1.4
	return out

## Two neighbors: that is where the gasket is thinnest.
func gasket_pair() -> Array[int]:
	var n := cylinders()
	if layout() == "v8": # two banks of four
		var bank := int(roll("bank") * 2.0) * 4
		var a := bank + mini(int(roll("gpair") * 3.0), 2)
		return [a, a + 1]
	var first := mini(int(roll("gpair") * (n - 1)), n - 2)
	return [first, first + 1]

func burnt_cylinder() -> int:
	var n := cylinders()
	var i := mini(int(roll("bcyl") * n), n - 1)
	if has("headGasket") and i in gasket_pair() and n > 2: # so that both can be read
		i = (gasket_pair()[1] + 1) % n
	return i

static func worst(list: Array[Dictionary]) -> int:
	var w := 0
	for i in list.size():
		if list[i].dry < list[w].dry:
			w = i
	return w

# ---------- stethoscope ----------

const NOISES := {"bigEnd": "bottom", "tappets": "top", "manifold": "manifold", "heatShield": "shield", "belt": "belt", "waterPump": "pump", "bearing": "hub"}
## What each place is called, and where EngineVoice keeps its sound.
const PLACES := {"top": ["the valve cover", "top"], "bottom": ["the oil pan", "bottom"], "manifold": ["the exhaust manifold", "top"], "shield": ["the heat shield", "under"],
	"belt": ["the fan belt", "belt"], "pump": ["the water pump", "belt"], "alternator": ["the alternator", "belt"], "carb": ["the carburetor", "bay"], "hub": ["the rear left hub", "wheel"]}

## 0 to 1: how loud it is with the tip on that place. 0.2 is what a healthy engine does everywhere.
func noise(place: String) -> float:
	var best := 0.12 + 0.10 * roll("quiet:" + place)
	for f: String in NOISES:
		if not has(f):
			continue
		var at: String = NOISES[f]
		if at == place:
			best = maxf(best, 0.84 + 0.12 * roll("loud:" + f))
		elif place == "hub" or at == "hub":
			continue
		elif _near(at, place):
			best = maxf(best, 0.44 + 0.1 * roll("near:" + place))
		else:
			best = maxf(best, 0.27)
	return best

func _near(a: String, b: String) -> bool:
	for g: Array in [["belt", "pump", "alternator"], ["manifold", "shield"], ["top", "carb"]]:
		if a in g and b in g:
			return true
	return false

## The places that make a noise of their own.
func noisy() -> Array[String]:
	var out: Array[String] = []
	for f: String in NOISES:
		if has(f):
			out.append(NOISES[f])
	return out

# ---------- analyser ----------

## What the traces show at an engine speed. gas 0..1, warm 0..1 (cold to fully hot).
## {mixture: air to fuel, vacuum: inHg, temp: C, wobble: how unsteady the vacuum is}
func engine(rpm: float, gas: float, warm := 1.0) -> Dictionary:
	var mix := between("mix", 14.5, 14.9) - 1.3 * gas
	var vac := between("vac", 18.4, 20.2) * (1.0 - 0.92 * gas) + 2.0 * clampf((rpm - 1500.0) / 2500.0, 0.0, 1.0) * (1.0 - gas)
	var wobble := 0.12
	if has("vacuumLeak"):
		mix += 2.6 * (1.0 - gas * 0.8) # what comes in through the split was never measured
		vac = vac * 0.68
		wobble = 0.5
	if has("fuelling"):
		mix -= between("rich", 2.2, 2.6)
	if has("airFilter"):
		mix -= 1.0 + 1.6 * clampf((rpm - 800.0) / 3000.0, 0.0, 1.0) # worse the more air it asks for
		vac += 2.2 * gas
	if has("plugs"):
		wobble = maxf(wobble, 1.1)
	if has("burntValve"):
		wobble = maxf(wobble, 1.6)
	var full := HOT if has("thermostat") else between("temp", 86.0, 92.0)
	return {"mixture": clampf(mix, 9.5, 18.5), "vacuum": clampf(vac, 0.0, 26.0), "temp": lerpf(58.0, full, warm), "wobble": wobble}

## kV each spark needs. A fouled plug needs hardly any, a dead lead asks for everything.
func spark() -> Array[float]:
	var out: Array[float] = []
	for i in cylinders():
		out.append(between("kv%d" % i, 9.4, 11.4))
	if has("plugs"):
		var a := int(roll("plug") * out.size())
		out[a] = between("plugkv", 3.2, 4.4)
		out[(a + 1 + int(roll("plug2") * (out.size() - 1))) % out.size()] = between("leadkv", 18.0, 22.0)
	return out

## Cooling system pumped up to 15 psi and left alone: what is left after a minute.
func pressure() -> float:
	return between("press", 5.0, 8.5) if has("heaterCore") else between("press", 14.4, 15.0)

## Water in the air of the cabin, percent. Rain that gets in leaves it dripping, a weeping heater only damp.
func damp() -> float:
	return between("damp", 86.0, 96.0) if has("screenSeal") else between("damp", 63.0, 71.0) if has("heaterCore") else between("damp", 41.0, 56.0)

## [what the dash says, what the engine has really turned], in miles.
func miles() -> Array[int]:
	var shown := int(car.get("miles", 80000))
	var real := maxi(int(car.get("trueMiles", shown)), shown)
	if has("clocked") and real < shown * 1.15:
		real = int(shown * between("clock", 1.7, 2.3))
	elif not has("clocked"):
		real = int(shown * between("clock", 0.98, 1.02))
	return [int(round(shown / 100.0)) * 100, int(round(real / 100.0)) * 100]

## Water in the oil from an engine that is never warm for long, percent.
func water_in_oil() -> float:
	return between("wateroil", 1.6, 2.6) if has("shortTrips") else between("wateroil", 0.0, 0.2)

## Hours it has spent above the red line. A careful owner never gets to one.
func thrashed() -> float:
	return between("thrash", 14.0, 41.0) if has("hardLife") else between("thrash", 0.0, 0.6)

## The second page of the analyser: [name, value, is it good, id]
func history() -> Array[Array]:
	var m := miles()
	return [["COOLING AT 15 PSI, 1 MIN LATER", "%.1f PSI" % pressure(), pressure() > 12.0, "pressure"], ["DAMP IN THE CABIN", "%d %%" % roundi(damp()), damp() < 60.0, "damp"],
		["WATER IN THE OIL", "%.1f %%" % water_in_oil(), water_in_oil() < 1.0, "water"], ["HOURS OVER THE RED LINE", "%.1f" % thrashed(), thrashed() < 5.0, "thrashed"],
		["MILES ON THE DASH", _thousands(m[0]), true, "dash"], ["MILES THE ENGINE HAS TURNED", _thousands(m[1]), m[1] < m[0] * 1.15, "turned"]]

static func _thousands(n: int) -> String:
	return "%d,%03d" % [n / 1000, n % 1000] if n >= 1000 else str(n)

# ---------- underneath ----------

## The four places the flashlight goes to: {name, points: [[id, where (a node of the car, or a part of the engine), what can be wrong there, what a sound one looks like]]}
## A point names what it may sit on. The first of these the car has is the one: a car with a live axle in front has no lower arm.
const UNDER := {
	"front": {"name": "Front end", "points": [["radiator", ["part_radiator"], ["radiator"], "Radiator dry"], ["rail", ["part_rail_r"], ["bentFrame"], "Rail straight"],
		["arm", ["part_arm_fr", "part_axle_front"], ["bushes", "alignment"], "Rubber good, thread even"], ["fender", ["fender_r"], ["sloppyFit", "respray"], "Factory bolts, factory paint"]]},
	"engine": {"name": "Engine and transmission", "points": [["block", ["oil_pan"], ["rockerGasket"], "Block dry"], ["bell", ["clutch", "flywheel", "gearbox"], ["rearMain"], "Bell housing dry"],
		["gearbox", ["gearbox"], ["clutchCable", "synchro"], "Cable has room, oil clean"]]},
	"middle": {"name": "Exhaust and rails", "points": [["exhaust", ["part_exhaust_mid"], ["exhaust"], "Pipe solid"], ["sill", ["part_rail_l"], ["frameRot"], "Rail solid"]]},
	"rear": {"name": "Rear suspension", "points": [["shock", ["part_shock_rl"], ["shocks"], "Shock dry"]]}}
## fault: [what it looks like (a kind of MechMarks), what you say when the light is on it]
const SEEN := {
	"radiator": ["wet", "Green crust, wet underneath"], "bentFrame": ["crack", "Rail kinked, creases in the paint"], "alignment": ["score", "Fresh clamp marks, thread uneven"],
	"sloppyFit": ["score", "Fender hangs on odd bolts"], "respray": ["score", "Overspray up here, metal is straight"], "rockerGasket": ["wet", "Oil has run down from the top"],
	"rearMain": ["wet", "Oil drips from the bell housing"], "clutchCable": ["score", "Cable adjuster is at its end"], "synchro": ["score", "Brass glitter on the drain plug"],
	"exhaust": ["rust", "A hole you can put a thumb in"], "frameRot": ["rust", "Rail comes off in flakes"], "bushes": ["crack", "Rubber split to the bolt"], "shocks": ["wet", "Wet from the seal down"]}

## What the light shows at a place: [{id, nodes, faults, kind, text}], one for each point, sound ones too.
func under(place: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for p: Array in UNDER[place].points:
		var bad: Array = p[2].filter(has)
		out.append({"id": p[0], "nodes": p[1], "faults": bad, "kind": SEEN[bad[0]][0] if bad else "", "text": ". ".join(bad.map(func(f: String) -> String: return SEEN[f][1])) if bad else p[3]})
	return out

# ---------- reading it back ----------

## The faults these readings point to, by nothing but the numbers. For the tests and for hints; the rules decide for themselves.
func verdict(kind: String) -> Array[String]:
	var out: Array[String] = []
	match kind:
		"multimeter":
			var rest := volts("battery")
			var crank := volts("battery", "crank")
			if rest < 11.9:
				out.append("battery")
			if volts("alternator", "run") < 13.0:
				out.append("alternator")
			if rest - crank < 1.2:
				out.append("starter")
			if volts("fuse_out") < 1.0:
				out.append("fuse")
			if volts("loom") < 10.0: # even a flat battery gives more than that
				out.append("loom")
		"compression":
			var c := compression()
			var w := worst(c)
			if c[w].wet - c[w].dry > 20.0 or c.any(func(x: Dictionary) -> bool: return x.wet - x.dry > 20.0):
				out.append("rings")
			for i in c.size():
				if c[i].dry < 62.0 and c[i].wet - c[i].dry < 12.0:
					out.append("burntValve")
					break
			for i in c.size() - 1:
				if c[i].dry < 110.0 and c[i + 1].dry < 110.0 and absf(c[i].dry - c[i + 1].dry) < 6.0 and c[i].wet - c[i].dry < 12.0 and c[i + 1].wet - c[i + 1].dry < 12.0:
					out.append("headGasket")
					break
		"stethoscope":
			for f: String in NOISES:
				if noise(NOISES[f]) > 0.75:
					out.append(f)
		"scanner":
			var idle := engine(850.0, 0.0)
			var up := engine(3200.0, 0.0)
			var kv := spark()
			if kv.min() < 6.0 or kv.max() > 16.0:
				out.append("plugs")
			if idle.vacuum < 16.0:
				out.append("vacuumLeak")
			if idle.mixture - up.mixture > 0.8:
				out.append("airFilter")
			var lean := 2.6 if idle.vacuum < 16.0 else 0.0
			var filter := 1.0 if idle.mixture - up.mixture > 0.8 else 0.0
			if idle.mixture - lean + filter < 13.0:
				out.append("fuelling")
			if idle.temp > 105.0:
				out.append("thermostat")
			if pressure() < 12.0:
				out.append("heaterCore")
			if damp() > 78.0:
				out.append("screenSeal")
			var m := miles()
			if m[1] > m[0] * 1.15:
				out.append("clocked")
			if thrashed() > 5.0:
				out.append("hardLife")
			if water_in_oil() > 1.0:
				out.append("shortTrips")
		"ramps":
			for p: String in UNDER:
				for s in under(p):
					out.append_array(s.faults)
	return out
