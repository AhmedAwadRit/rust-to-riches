class_name Playground
extends RefCounted
## The free workshop: take any car you like, in any state, with every tool, money for every part and a day that never ends. Nothing of it is saved.

const STATES := [["Two small things", "small"], ["A long list", "long"], ["A wreck", "wreck"]]
const PICTURE := "res://assets/ui/cars/%s.jpg"

## What the page with the cars shows. The cheap ones first, and at the end the one you do not choose.
static func page(here := false) -> Dictionary:
	var all: Array = SimModels.MODELS.values()
	all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.clean < b.clean)
	var cars: Array = all.map(func(m: Dictionary) -> Dictionary: return {"id": m.id, "name": "%s %s" % [m.make, m.name], "kind": m.kind, "picture": PICTURE % m.id})
	cars.append({"id": "any", "name": "Surprise me", "kind": "You find out what is wrong"})
	return {"cars": cars, "states": STATES, "state": "small", "here": here}

## Every bay is taken: this one makes room. {} when there is a place.
static func goes(g: Dictionary) -> Dictionary:
	if SimGame.has_room(g):
		return {}
	for c: Dictionary in g.cars:
		if c.get("status", "bay") == "sale":
			return c
	return g.cars[0]

## It stands in a bay now.
static func add(g: Dictionary, model: String, state: String) -> Dictionary:
	var out := goes(g)
	if out:
		g.cars = SimMath.without(g.cars, out)
	var car: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return _make(g, r, model, state))
	car.merge({"paid": 0, "boughtDay": g.day, "status": "bay", "sellerName": "the free workshop"}, true)
	g.cars.append(car)
	SimPlay.take_slot(g, car)
	return car

static func _make(g: Dictionary, r: SimRng, model: String, state: String) -> Dictionary:
	if not SimModels.MODELS.has(model):
		model = r.pick(SimModels.MODELS.keys())
		state = r.pick(["long", "wreck"])
	var car := SimCar.create(r, model, SimGame._uid(g, "c"), {"small": 0.2, "wreck": 1.0}.get(state, 0.6))
	if state == "small": # you know what it is, and can begin at once
		Lifeline.two_small_things(g, r, car)
		car.body.merge({"mismatch": null, "mismatchHex": null}, true)
		car.body.dents = car.body.dents.slice(0, 1)
	return car
