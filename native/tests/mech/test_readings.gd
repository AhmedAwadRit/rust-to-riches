extends "res://tests/mech/base.gd"
## Do the instruments tell the truth? What a player can read off them must lead to the faults the rules will name, and to no others.

const KINDS := ["multimeter", "compression", "stethoscope", "scanner", "ramps"]
## Nothing on the instrument gives these away by itself: they are what is left when everything reads well.
const BY_ELIMINATION := ["valveSeals", "condensation"]

func _car(faults: Array, seed_value: int, model := "pico") -> Dictionary:
	var signs := {}
	for f: String in faults:
		signs[f] = []
	return {"id": "t%d" % seed_value, "model": model, "year": 1990, "seed": seed_value, "miles": 84000, "trueMiles": 171000 if "clocked" in faults else 84000, "signs": signs}

func _models() -> Array:
	return ["pico", "nonna", "goshawk", "brute"] # four, two, six, eight cylinders

func _say(r: Readings, kind: String) -> String:
	match kind:
		"compression": return str(r.compression().map(func(c: Dictionary) -> Array: return [int(c.dry), int(c.wet)]))
		"multimeter": return "%.1f %.1f %.1f" % [r.volts("battery"), r.volts("battery", "crank"), r.volts("alternator", "run")]
	return ""

func test_a_sound_car_reads_well() -> void:
	for kind: String in KINDS:
		for m: String in _models():
			for s in 60:
				var r := Readings.of(_car([], s * 7919 + 3, m))
				if not eq(r.verdict(kind), [], "%s on a sound %s, seed %d %s" % [kind, m, s, _say(r, kind)]):
					break

func test_every_fault_can_be_read() -> void:
	for kind: String in KINDS:
		for f: String in SimFaults.CHECKS[kind].settles:
			if f in BY_ELIMINATION:
				continue
			for m: String in _models():
				for s in 40:
					var r := Readings.of(_car([f], s * 104729 + 11, m))
					if not eq(r.verdict(kind), [f], "%s, %s on a %s, seed %d %s" % [f, kind, m, s, _say(r, kind)]):
						break

func test_two_faults_do_not_hide_each_other() -> void:
	for kind: String in KINDS:
		var all: Array = SimFaults.CHECKS[kind].settles
		for a: String in all:
			for b: String in all:
				if a >= b or a in BY_ELIMINATION or b in BY_ELIMINATION:
					continue
				var bad := 0
				var last := ""
				for s in 25:
					var r := Readings.of(_car([a, b], s * 7001 + 5))
					var v := r.verdict(kind)
					if not (a in v and b in v and v.size() == 2):
						bad += 1
						last = "%s %s" % [v, _say(r, kind)]
				ok(bad == 0, "%s with %s on the %s: %d of 25 read wrong, last %s" % [a, b, kind, bad, last])

func test_the_same_car_reads_the_same() -> void:
	var a := Readings.of(_car(["rings", "battery"], 42))
	var b := Readings.of(_car(["rings", "battery"], 42))
	eq(a.compression(), b.compression(), "compression")
	eq(a.volts("battery", "crank"), b.volts("battery", "crank"), "volts")
	ok(a.volts("battery") != Readings.of(_car(["rings", "battery"], 43)).volts("battery"), "another car reads differently")

func test_numbers_are_believable() -> void:
	for s in 50:
		var r := Readings.of(_car([], s))
		for pair: Array in [["rest", r.volts("battery")], ["crank", r.volts("battery", "crank")], ["charge", r.volts("alternator", "run")], ["fuse", r.volts("fuse_out")], ["loom", r.volts("loom")],
				["mixture", r.engine(850, 0).mixture], ["vacuum", r.engine(850, 0).vacuum], ["temp", r.engine(850, 0).temp], ["pressure", r.pressure()]]:
			var g: Array = Readings.GOOD[pair[0]]
			ok(pair[1] >= g[0] and pair[1] <= g[1], "%s reads %.2f on a sound car, and the card says %s" % [pair[0], pair[1], g])
		for c in r.compression():
			ok(c.dry >= Readings.GOOD.compression[0] and c.dry <= Readings.GOOD.compression[1], "compression %.0f" % c.dry)
		for k in r.spark():
			ok(k >= Readings.GOOD.spark[0] and k <= Readings.GOOD.spark[1], "spark %.1f" % k)
	for m: String in _models():
		eq(Readings.of(_car([], 1, m)).compression().size(), {"pico": 4, "nonna": 2, "goshawk": 6, "brute": 8}[m], "cylinders of a %s" % m)
