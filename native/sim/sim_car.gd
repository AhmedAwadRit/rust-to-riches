class_name SimCar
extends RefCounted
## One car: how it is made up, what a look at it tells you, and what it is worth.
##
## A car is a plain Dictionary, the same one the browser game kept:
## {id, model, year, seed, color, miles, trueMiles, signs, body, known, receipts, paid, spent, hours, ...}
## `signs` is the truth: {fault: [symptoms it shows on this car]}. `known` is what you have found out.
## Never show the player anything from `signs`. Everything they may see comes from `known`.

const LABOR_RATE := 40
const WEAK_ODDS := 34 # against 3 to 9 for an ordinary fault
const PART_PRICE := {"scrap": 0.4, "new": 1.0, "oem": 1.65}

# ---------- making one ----------

static func odds_of(m: Dictionary, f: Dictionary) -> float:
	return WEAK_ODDS if m.weak.has(f.id) else f.odds * 0.15 if m.solid.has(f.id) else float(f.odds)

## `rough` 0..1: how badly treated the car is. It drives the number of faults, the rust and the dirt together.
## The order of the dice matters: change it and every seed gives other cars.
static func create(r: SimRng, model: String, id: String, rough := 0.5) -> Dictionary:
	var m: Dictionary = SimModels.MODELS[model]
	var classic: bool = m.tags.has("classic")
	var year := r.whole(m.years[0], m.years[1])
	var true_miles := SimMath.js_round((r.between(55, 150) + rough * 60.0) * (0.5 if classic else 1.0)) * 1000 + r.whole(0, 999)

	var count := clampi(SimMath.js_round(1.0 + rough * 4.5 + r.between(-1, 1)), 1, 6)
	var signs := {}
	while signs.size() < count:
		var f: Dictionary = r.weighted(SimFaults.REAL, func(x: Dictionary) -> float: return 0.0 if signs.has(x.id) else odds_of(m, x))
		if not signs.has(f.id):
			signs[f.id] = _show(r, f)
	# False alarms keep a symptom from ever being a certainty.
	var alarms: int = r.weighted([0, 1, 2], func(n: int) -> float: return [4.0, 5.0, 2.0][n])
	for i in alarms:
		var f: Dictionary = r.weighted(SimFaults.ALARMS, func(x: Dictionary) -> float: return 0.0 if signs.has(x.id) else float(x.odds))
		if not signs.has(f.id):
			signs[f.id] = _show(r, f)

	var rust_level := clampf((0.15 + rough * 0.75) * m.rustProne * r.between(0.6, 1.25), 0.04, 1.0)
	var cover := r.between(0.35, 0.95) if r.chance(0.38) else 0.0 # share of the rust someone has already hidden
	var crashed := signs.has("bentFrame") or signs.has("respray")
	var mismatch: Variant = null
	if _all_signs(signs).has("paintMismatch"):
		mismatch = "other" if r.chance(0.35) else "shade"
	var dirt := clampf(rough * 0.9 + r.between(-0.25, 0.35), 0.05, 1.0)
	var n_dents := clampi(SimMath.js_round(rough * 4.0 + r.between(-1, 1.5) + (1 if crashed else 0)), 0, 6)

	var shown := SimMath.js_round(true_miles * r.between(0.42, 0.65)) if signs.has("clocked") else true_miles
	var car := {
		"id": id, "model": model, "year": year, "seed": r.whole(1, 2147483647), "color": r.pick(m.colors),
		"miles": shown, "trueMiles": true_miles, "signs": signs,
		"body": {
			"rustLevel": rust_level, "cover": cover, "dirt": dirt, "mismatch": mismatch, "mismatchHex": r.pick(m.colors) if mismatch == "other" else null,
			"dents": [], "metrics": null, "map": null, "paint": null,
		},
		"known": {"seen": [], "checks": [], "proven": [], "cleared": [], "fitted": {}, "magnet": false, "miles": false},
		"receipts": [], "paid": 0, "spent": 0, "hours": 0,
	}
	for i in n_dents:
		car.body.dents.append({"seed": r.whole(1, 1000000000), "size": r.between(0.13, 0.3), "out": 0})
	car.body.metrics = estimate_metrics(car)
	return car

## Which of its symptoms this fault gives off on this car. A sure one costs no roll.
static func _show(r: SimRng, f: Dictionary) -> Array:
	return f.signs.keys().filter(func(s: String) -> bool: return f.signs[s] >= 1 or r.chance(f.signs[s]))

static func _all_signs(signs: Dictionary) -> Array:
	var out := []
	for f: String in signs:
		for s: String in signs[f]:
			if not out.has(s):
				out.append(s)
	return out

## Shares of the body, 0..1, for a car whose real surface nobody has measured yet. SimSurface.measure() gives the real ones.
static func estimate_metrics(car: Dictionary) -> Dictionary:
	var b: Dictionary = car.body
	var total: float = 0.24 * pow(b.rustLevel, 1.3)
	return {"rust": total * (1.0 - b.cover), "hidden": total * b.cover, "bare": 0, "primer": 0, "fresh": 0, "dirt": b.dirt * 0.8}

# ---------- reading it ----------

static func has_fault(car: Dictionary, id: Variant) -> bool:
	return car.signs.has(id)

static func real_faults(car: Dictionary) -> Array:
	return car.signs.keys().filter(func(id: String) -> bool: return not SimFaults.FAULTS[id].benign)

## Every symptom the car has right now, each one once. For sound, smoke and what a check looks like, not for text.
static func active_symptoms(car: Dictionary) -> Array:
	return _all_signs(car.signs)

## Look at something. Returns only what is new: {seen, proven, cleared}.
static func run_check(car: Dictionary, check_id: String) -> Dictionary:
	var check: Dictionary = SimFaults.CHECKS[check_id]
	var k: Dictionary = car.known
	var active := active_symptoms(car)
	var out := {"seen": [], "proven": [], "cleared": []}
	var seen: Array = k.seen.duplicate()
	var proven: Array = k.proven.duplicate()
	var cleared: Array = k.cleared.duplicate()
	var prove := func(id: String) -> void:
		if not proven.has(id):
			proven.append(id)
			cleared.erase(id)
			out.proven.append(id)
	var clear := func(id: String) -> void:
		if not cleared.has(id) and not proven.has(id):
			cleared.append(id)
			out.cleared.append(id)

	for s: String in check.shows:
		if active.has(s):
			if not seen.has(s):
				seen.append(s)
				out.seen.append(s)
		else:
			for c: String in SimFaults.SYMPTOMS[s].causes:
				if SimFaults.FAULTS[c].signs[s] >= 1: # it would always show, and it did not
					clear.call(c)
	for f: String in check.get("settles", []):
		(prove if has_fault(car, f) else clear).call(f)
	if check_id == "scanner":
		k.miles = true

	# Elimination: if only one cause is left standing, that is your answer.
	for s: String in seen:
		var left: Array = SimFaults.SYMPTOMS[s].causes.filter(func(c: String) -> bool: return not cleared.has(c))
		if left.size() == 1:
			prove.call(left[0])
	k.seen = seen
	k.proven = proven
	k.cleared = cleared
	if not k.checks.has(check_id):
		k.checks.append(check_id)
	return out

## Symptoms you have seen but cannot explain yet, with what they might be: [{symptom, causes}].
static func suspicions(car: Dictionary) -> Array:
	var k: Dictionary = car.known
	var out := []
	for s: String in k.seen:
		var causes: Array = SimFaults.SYMPTOMS[s].causes
		if not SimMath.overlap(causes, k.proven):
			out.append({"symptom": s, "causes": causes.filter(func(c: String) -> bool: return not k.cleared.has(c))})
	return out

# ---------- money ----------

## Prices people say out loud: tens, fifties, hundreds, five hundreds.
static func round_money(v: float) -> int:
	var step := 10 if v < 1000 else 50 if v < 10000 else 100 if v < 40000 else 500
	return maxi(step, SimMath.js_round(v / step) * step)

## What a sound one of this age and mileage sells for. `miles` below 0 means what the odometer says.
static func clean_value(car: Dictionary, demand := 1.0, miles := -1.0) -> float:
	var m: Dictionary = SimModels.MODELS[car.model]
	if miles < 0.0:
		miles = car.miles
	var t: float = float(car.year - m.years[0]) / maxf(1.0, m.years[1] - m.years[0])
	var expected := 60000.0 if m.tags.has("classic") else 115000.0
	return m.clean * (0.88 + 0.24 * t) * clampf(1.24 - 0.24 * (miles / expected), 0.68, 1.18) * demand

static func scrap_value(car: Dictionary) -> float:
	return SimModels.MODELS[car.model].clean * 0.06 + 90.0

static func part_cost(car: Dictionary, id: String, source := "new") -> int:
	return maxi(2, SimMath.js_round(SimFaults.FAULTS[id].cost * SimModels.MODELS[car.model].parts * PART_PRICE[source]))

## How much more a fault worries the people who buy dear cars: 1 on the cheapest ones, about 3 on a supercar.
## The browser game went by the price of the parts alone. A fault took 14 percent off a Pico and 2 off a Cuneo, so from the middle of a
## career on it did not matter what was wrong with a car, and it did not pay to find out. Changed on purpose, see make_golden.mjs.
static func stakes(car: Dictionary) -> float:
	var m: Dictionary = SimModels.MODELS[car.model]
	return maxf(1.0, pow(m.clean / (4700.0 * m.parts), 0.7))

## What a fault takes off the price.
static func fault_drop(car: Dictionary, id: String) -> float:
	var f: Dictionary = SimFaults.FAULTS[id]
	if f.benign:
		return 0.0
	if id == "clocked":
		return clean_value(car) - clean_value(car, 1.0, car.trueMiles)
	return (f.cost * SimModels.MODELS[car.model].parts + f.hours * LABOR_RATE) * f.scare * stakes(car)

## What an unproven symptom is worth in an argument: the average of what it might be.
static func suspicion_drop(car: Dictionary, s: String) -> float:
	var sum := 0.0
	var n := 0
	for c: String in SimFaults.SYMPTOMS[s].causes:
		if not car.known.cleared.has(c):
			sum += fault_drop(car, c)
			n += 1
	return sum / maxi(1, n)

static func _curve(x: float, most: float, k: float) -> float:
	return most * (1.0 - exp(-x * k))

## What the look of the body does to the price: [{id, label, amount}], amounts below zero except for a fresh respray.
## `hidden` also counts rust under the paint. `fuss` is how much this person minds.
static func body_lines(car: Dictionary, hidden := false, fuss := 1.0) -> Array:
	var b: Dictionary = car.body
	var m: Dictionary = b.metrics
	var v := clean_value(car)
	var lines := []
	var put := func(id: String, label: String, share: float) -> void:
		if share > 0.004:
			lines.append({"id": id, "label": label, "amount": -v * share * fuss})
	var patchy: float = m.get("patchy", 0.0)
	put.call("rust", "Visible rust", _curve(m.rust, 0.36, 11))
	put.call("bare", "Bare metal and primer", _curve(m.bare + m.primer, 0.3, 9))
	if hidden:
		put.call("hidden", "Rust under the paint", _curve(m.hidden, 0.36, 11))
	put.call("patchy", "Two colors, not on purpose", _curve(patchy, 0.3, 7))
	if m.get("fresh", 0.0) > 0.85 and patchy <= 0.02:
		lines.append({"id": "respray", "label": "Fresh respray", "amount": v * (0.08 if b.get("booth", false) else 0.05)})
	put.call("dirt", "Filthy", 0.07 * clampf(m.dirt, 0.0, 1.0))
	var dents := 0.0
	for d: Dictionary in b.dents:
		dents += (1.0 - d["out"]) * (0.6 + d["size"] * 2.0)
	put.call("dents", "Dents", 0.022 * dents)
	if b.get("mismatch"):
		var other: bool = b.mismatch == "other"
		put.call("mismatch", "Odd-colored panel" if other else "Mismatched panel", 0.05 if other else 0.03)
	return lines

## The full sum: {value, lines}. Options: faults, symptoms (lists of ids), hidden, demand, fuss.
static func appraise(car: Dictionary, o := {}) -> Dictionary:
	var lines := [{"id": "clean", "label": "Clean example", "amount": clean_value(car, o.get("demand", 1.0))}]
	lines.append_array(body_lines(car, o.get("hidden", false), o.get("fuss", 1.0)))
	for f: String in o.get("faults", []):
		var d := fault_drop(car, f)
		if d != 0.0:
			lines.append({"id": f, "label": SimFaults.FAULTS[f].name, "amount": -d})
	for s: String in o.get("symptoms", []):
		var d := suspicion_drop(car, s) * 0.5
		if d != 0.0:
			lines.append({"id": s, "label": SimFaults.SYMPTOMS[s].short, "amount": -d})
	var extra := 0.0
	for x: Dictionary in car.receipts:
		extra += x.bonus
	if extra != 0.0:
		lines.append({"id": "receipts", "label": "Receipts for new parts", "amount": extra})
	var sum := 0.0
	for l: Dictionary in lines:
		sum += l.amount
	return {"value": maxf(scrap_value(car), sum), "lines": lines}

## What the car is worth given only what you know about it.
static func your_estimate(car: Dictionary, demand := 1.0) -> Dictionary:
	return appraise(car, {"faults": car.known.proven, "symptoms": suspicions(car).map(func(s: Dictionary) -> String: return s.symptom), "hidden": car.known.magnet, "demand": demand})

## What it is really worth. For the rules only: showing this to the player gives the game away.
static func true_worth(car: Dictionary, demand := 1.0) -> Dictionary:
	return appraise(car, {"faults": real_faults(car), "hidden": true, "demand": demand})
