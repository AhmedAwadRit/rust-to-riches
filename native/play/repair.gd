class_name Repair
extends Node
## Your hands on one car's engine. WorkMode turns the bolts; this passes what they did on to the rules:
## seeing a part proves or clears a fault, and a new one done up tight cures it. It takes as long as your hands take, and none of the day.

signal finished
signal found(result: Dictionary)          ## same shape as a check: {seen, proven, cleared, learned}
signal cured(fault: String, part: String)
signal ran_out(part: String, fluid: String, caught: bool)

## Repairs without a part in a box: you set something right yourself, step by step (mech/meters/). fault: which work it is
const BY_HAND := {"sloppyFit": "panel", "alignment": "align", "frameRot": "weld", "bentFrame": "pull"}
const DONE := {"sloppyFit": "Panel hung", "alignment": "Wheels aligned", "frameRot": "Rail plated and sealed", "bentFrame": "Frame pulled straight"}

var work := WorkMode.new()
var tools: MechTools
var car: Car
var _paid := {}                           ## part: what it cost, until it is credited
var _minutes := 0.0                       ## worked since the last credit

func _ready() -> void:
	add_child(work)
	work.events.connect(_events)
	work.left.connect(_left)
	work.message.connect(func(t: String, k: String) -> void: Game.tell(t, k))
	work.turning_to.connect(func(part: String) -> void: car.open_for(part, true))
	work.waiting = func() -> Array: return (Game.extra_of(car.car).get("shelf", []) as Array).map(func(x: Dictionary) -> String: return x.part)

func begin(c: Car, player: Player, part := "") -> bool:
	car = c
	car.add_engine()
	if car.engine == null:
		Game.tell("This engine is not ready to be worked on yet.", "warn")
		return false
	if car.engine_on:
		car.stop_engine()
	tools = toolbox()
	_paid = Game.extra_of(car.car).get("paid", {})
	_minutes = 0.0
	player.enabled = false
	car.open_for(part, true)
	car.at_work(true)
	work.enter(car.engine, tools, player.cam, part)
	return true

## Hand tools you start with, plus what the garage has bought. Kept in the save.
static func toolbox() -> MechTools:
	var saved: Variant = Game.extra.get("toolbox")
	var t := MechTools.fresh(Game.free)
	if saved is Dictionary:
		for id: String in saved.get("owned", []):
			if not t.owned.has(id):
				t.owned.append(id)
		for id: String in saved.get("sets", []):
			if not t.sets.has(id):
				t.sets.append(id)
		t.uses.merge(saved.get("uses", {}), true)
	t.from_sim(Game.g.get("tools", []))
	return t

static func keep(t: MechTools) -> void:
	Game.extra.toolbox = {"owned": t.owned.duplicate(), "sets": t.sets.duplicate(), "uses": t.uses.duplicate()}

func _process(_dt: float) -> void:
	if work.active and car and car.asm:
		var m := car.asm.take_minutes()
		if m > 0.0:
			_minutes += m
			car.car.hours = float(car.car.get("hours", 0)) + m / 60.0

func _events(list: Array) -> void:
	var g := Game.g
	var c := car.car
	for e: Dictionary in list:
		match e.type:
			"proved", "cleared":
				var r: Dictionary = SimGame.found(g, c, e.faults if e.type == "proved" else [], e.faults if e.type == "cleared" else [])
				if not r.proven.is_empty() or not r.cleared.is_empty():
					found.emit(r)
			"cured", "renewed":
				for f: String in e.faults:
					_credit(f, e)
			"set_right":
				for f: String in e.faults:
					SimGame.set_right(c, f)
				car.set_condition(car.signs(), int(c.get("seed", 1)))
				Game.tell(car.asm.about(e.part, "The {name} hold{s} now, as {they} should have the first time."), "good")
			"hardware":
				if int(e.price) > 0:
					SimGame.spend(g, e.price, "Bolts and seals")
					c.spent += int(e.price)
					Game.charge(c, "parts", int(e.price))
			"part_off":
				if _unpack(car, e.part):
					Game.tell(car.asm.about(e.part, "Here {is} the new {name}. Put {it} in."), "good")
			"spill":
				ran_out.emit(e.part, e.fluid, false)
				Game.tell("That was full of %s, and now the floor is. Next time, put the drain pan under the car first." % e.fluid, "warn")
			"drained":
				ran_out.emit(e.part, e.fluid, true)
				Game.tell("The %s runs into the pan. It goes back in later and costs you nothing." % e.fluid, "good")
	Game.soon()

## The parts were paid for when you bought them, and the time ran while you worked. A quick job still counts what it takes a mechanic.
func _credit(f: String, e: Dictionary) -> void:
	var g := Game.g
	var c := car.car
	if not SimFaults.FAULTS.has(f) or not SimFaults.FAULTS[f].fixable:
		return
	var cost := 0
	for p: String in e.parts:
		cost += int(_paid.get(p, 0))
		_paid.erase(p)
	Game.extra_of(c).paid = _paid
	var grade: String = e.grade if SimGame.SOURCES.has(e.grade) else "new"
	var hours := maxf(0.0, SimGame.fit_hours(f, grade, e.care, g) - _minutes / 60.0)
	_minutes = 0.0
	var before: bool = c.signs.has(f)
	var r: Dictionary = Game.untimed(func() -> Dictionary: return SimGame.fit_part(g, c, f, grade, e.care, {"cost": cost, "hours": 0.0 if Game.free else hours}))
	if not r.ok:
		return
	# A junkyard part can be as bad as the one it replaces. The rules know, you find out.
	car.asm.set_faults(c.signs.keys())
	car.set_condition(car.signs(), int(c.get("seed", 1)))
	if e.type == "cured" or before:
		cured.emit(f, e.parts[0])

## Buy a part you fit by hand. If the old one is off already, the new one is in its place on the bench. If not, it waits on the shelf.
func buy(c: Car, part: String, grade: String) -> Dictionary:
	c.add_engine()
	var price := Assembly.price_of(c.asm.parts[part], grade, SimModels.MODELS[c.car.model].parts)
	if price > Game.g.cash:
		return {"ok": false, "why": "It costs %s. You have %s." % [SimHaggle.money(price), SimHaggle.money(Game.g.cash)]}
	SimGame.spend(Game.g, price, "%s for the %s" % [Facts.up(c.asm.name_of(part)), SimModels.MODELS[c.car.model].name])
	c.car.spent += price
	Game.charge(c.car, "parts", price)
	var x := Game.extra_of(c.car)
	var paid: Dictionary = x.get("paid", {})
	paid[part] = int(paid.get(part, 0)) + price
	x.paid = paid
	if work.active and car == c:
		_paid = paid
	var shelf: Array = x.get("shelf", [])
	shelf.append({"part": part, "grade": grade})
	x.shelf = shelf
	var there := not c.asm.is_on(part) and _unpack(c, part)
	Game.soon()
	return {"ok": true, "price": price, "waiting": not there}

## The new part goes where the old one lay.
func _unpack(c: Car, part: String) -> bool:
	var shelf: Array = Game.extra_of(c.car).get("shelf", [])
	for x: Dictionary in shelf:
		if x.part == part:
			var r: Dictionary = c.engine.swap(part, x.grade) if c.engine else c.asm.swap(part, x.grade)
			if r.ok:
				shelf.erase(x)
				return true
	return false

## A job that has no parts to touch yet: fitted in one go, with the time and money of the rules.
func job(c: Car, fault: String, grade: String) -> Dictionary:
	var g := Game.g
	var r: Dictionary = Game.untimed(func() -> Dictionary: return SimGame.fit_part(g, c.car, fault, grade, 0.65))
	if r.ok:
		Game.charge(c.car, "parts", r.cost)
		c.set_condition(c.signs(), int(c.car.get("seed", 1)))
		if c.asm:
			c.asm.set_faults(c.car.signs.keys())
		Game.soon()
	return r

func _left() -> void:
	keep(tools)
	car.at_work(false)
	car.remember()
	Game.save()
	finished.emit()
