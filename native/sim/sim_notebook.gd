class_name SimNotebook
extends RefCounted
## What you have learned about each kind of car.
##
## Every model has three weak spots and a couple of parts that never give trouble. Nobody tells you which.
## Prove one on a car and it goes in the notebook, and from then on it helps with every car like it.
## g.notes is {model: {habits: [fault], sold?, best?}}.

static func _page(g: Dictionary, model: String) -> Dictionary:
	if g.get("notes") == null:
		g.notes = {}
	if not g.notes.has(model):
		g.notes[model] = {"habits": []}
	return g.notes[model]

static func habits(g: Dictionary, model: String) -> Array:
	var notes: Variant = g.get("notes")
	return notes[model].habits if notes and notes.has(model) else []

## Knowing all three makes every check on this kind of car a minute quicker.
static func mastered(g: Dictionary, model: String) -> bool:
	return habits(g, model).size() >= SimModels.MODELS[model].weak.size()

static func is_weak(model: String, id: Variant) -> bool:
	return SimModels.MODELS[model].weak.has(id)

## Remember having looked at one, so the notebook has a page for it.
static func meet(g: Dictionary, car: Dictionary) -> void:
	_page(g, car.model)

## Write down whatever this car has just proved. Returns only what is new.
static func learn(g: Dictionary, car: Dictionary) -> Array:
	var p := _page(g, car.model)
	var fresh: Array = car.known.proven.filter(func(f: String) -> bool: return is_weak(car.model, f) and not p.habits.has(f))
	p.habits.append_array(fresh)
	return fresh

static func sold(g: Dictionary, car: Dictionary, profit: float) -> void:
	var p := _page(g, car.model)
	p.sold = p.get("sold", 0) + 1
	p.best = maxi(p.best, SimMath.js_round(profit)) if p.has("best") else SimMath.js_round(profit)

## What a check costs in minutes. Someone who knows all three weak spots goes straight to them.
static func minutes(g: Dictionary, car: Dictionary, check_id: String) -> int:
	return maxi(1, SimFaults.CHECKS[check_id].min - (1 if mastered(g, car.model) else 0))

## Which plain checks could show this fault, not counting the ones already done.
static func _look_for(car: Dictionary, id: String) -> Array:
	var out := []
	for s: String in SimFaults.FAULTS[id].signs:
		var c: String = SimFaults.SYMPTOMS[s].check
		if not out.has(c) and not car.known.checks.has(c):
			out.append(c)
	return out

## The next useful thing to do about it: look, else drive, else a tool you own. Null when nothing here can tell you.
static func next_check(g: Dictionary, car: Dictionary, id: String, drive := true) -> Variant:
	var plain := _look_for(car, id)
	for c: String in plain:
		if not SimFaults.CHECKS[c].get("drive", false):
			return c
	if drive and plain:
		return plain[0]
	for c: String in SimFaults.CHECKS:
		var x: Dictionary = SimFaults.CHECKS[c]
		if x.has("tool") and g.tools.has(x.tool) and x.settles.has(id) and not car.known.checks.has(c):
			return c
	return null

## The weak spots you know about, and what you have found out about them on this car: [{id, name, checks, state}].
## state: bad, ok, doubt (a sign points at it) or unknown.
static func spots(g: Dictionary, car: Dictionary) -> Array:
	var k: Dictionary = car.known
	var sus := SimCar.suspicions(car)
	var out := []
	for id: String in habits(g, car.model):
		var state := "unknown"
		if k.proven.has(id):
			state = "bad"
		elif k.cleared.has(id):
			state = "ok"
		elif sus.any(func(s: Dictionary) -> bool: return s.causes.has(id)):
			state = "doubt"
		elif k.fitted.has(id):
			state = "ok"
		out.append({"id": id, "name": SimFaults.FAULTS[id].name, "checks": _look_for(car, id), "state": state})
	return out

## "They all go there." Something to say about a weak spot you have not looked at. One per seller.
static func bluffs(g: Dictionary, car: Dictionary) -> Array:
	var out := []
	for s: Dictionary in spots(g, car):
		var drop := SimCar.fault_drop(car, s.id) * 0.2
		if s.state == "unknown" and drop >= 8:
			out.append({"id": "habit-" + s.id, "kind": "habit", "fault": s.id, "label": s.name, "drop": drop})
	return out
