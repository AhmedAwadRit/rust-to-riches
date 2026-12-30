class_name Repair
extends Node
## Your hands on one car's engine. WorkMode turns the bolts; this passes what they did on to the rules:
## seeing a part proves or clears a fault, a new one done up tight cures it, and all of it takes time off the day.

signal finished
signal found(result: Dictionary)          ## same shape as a check: {seen, proven, cleared, learned}
signal cured(fault: String, part: String)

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
	if Game.g.get("tools", []).has("airTools") and not t.owned.has("impact_wrench"):
		t.owned.append("impact_wrench")
	return t

static func keep(t: MechTools) -> void:
	Game.extra.toolbox = {"owned": t.owned.duplicate(), "sets": t.sets.duplicate(), "uses": t.uses.duplicate()}

func _process(_dt: float) -> void:
	if work.active and car and car.asm:
		var m := car.asm.take_minutes()
		if m > 0.0:
			_minutes += m
			car.car.hours = float(car.car.get("hours", 0)) + m / 60.0
			Game.spend_minutes(m)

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
			"hardware":
				if int(e.price) > 0:
					SimGame.spend(g, e.price, "Bolts and seals")
					c.spent += int(e.price)
			"spill":
				Game.tell("That is all over the floor now. Next time, put the pan under it.", "warn")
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
	var r: Dictionary = SimGame.fit_part(g, c, f, grade, e.care, {"cost": cost, "hours": 0.0 if Game.free else hours})
	if not r.ok:
		return
	# A junkyard part can be as bad as the one it replaces. The rules know, you find out.
	car.asm.set_faults(c.signs.keys())
	car.set_condition(car.signs(), int(c.get("seed", 1)))
	if e.type == "cured" or before:
		cured.emit(f, e.parts[0])

## Buy a part for this car. It lies on the bench until you fit it.
func buy(part: String, grade: String) -> Dictionary:
	var price := price_of(part, grade)
	if price > Game.g.cash:
		return {"ok": false, "why": "It costs %s. You have %s." % [SimHaggle.money(price), SimHaggle.money(Game.g.cash)]}
	var r := work.new_part(part, grade)
	if not r.ok:
		return r
	SimGame.spend(Game.g, price, "%s for the %s" % [car.asm.name_of(part), SimModels.MODELS[car.car.model].name])
	car.car.spent += price
	_paid[part] = price
	Game.extra_of(car.car).paid = _paid
	Game.soon()
	return {"ok": true, "price": price}

func price_of(part: String, grade: String) -> int:
	return Assembly.price_of(car.asm.parts[part], grade, SimModels.MODELS[car.car.model].parts)

func _left() -> void:
	keep(tools)
	car.remember()
	Game.save()
	finished.emit()
