class_name Lifeline
extends RefCounted
## A helping hand, so that nobody is thrown out of the game for having no money. The landlord waits once for the rent and takes it from the next sale,
## and who has no car and cannot pay for any in the paper finds one at the door in the morning. Settings, Gameplay, turns it off: then the career ends.

## What can be wrong with a car that somebody gives away: small things, for little money and with the tools everybody has.
const SMALL := {"rockerGasket": "a new valve cover gasket", "airFilter": "a new air filter", "belt": "a new fan belt", "plugs": "new plugs and leads"}
const UNDER_THE_SEAT := 80.0 ## so much is there at least, for parts and paint

static func on() -> bool:
	return not Game.free and Game.practice == "" and (Settings.get_value("gameplay", "helping_hand", true) or _lesson())

static func _lesson() -> bool:
	return (Game.extra.get("tutorial", {}) as Dictionary).get("on", false)

## What the landlord still gets from you.
static func owed() -> float:
	return Game.extra.get("owed", 0.0)

## No car, and none in the paper that you could pay for, even after a hard talk. Nobody gets out of that alone.
static func stuck(g: Dictionary) -> bool:
	return g.cars.is_empty() and not g.listings.any(func(l: Dictionary) -> bool: return l.ask * 0.8 <= g.cash)

## Before the night in which the rent is due. True when the landlord waits for a part of it.
static func wait_for_rent(g: Dictionary) -> bool:
	if not on() or g.ownsLot or int(g.day) % SimGame.RENT_EVERY != 0:
		return false
	var rent: float = SimGame.bay_info(g).rent
	var short: float = rent - g.cash
	if short <= 0.0:
		return false
	if owed() > 0.0 and g.cars and not _lesson(): # not a second time: now a car goes, and that settles it. The lesson needs its car
		Game.extra.owed = 0.0
		return false
	SimGame.earn(g, short, "The landlord waits for this much")
	Game.extra.owed = minf(owed() + short, rent)
	return true

## Money came in: the landlord first. Returns what was paid.
static func settle(g: Dictionary) -> float:
	var pay: float = floorf(clampf(owed(), 0.0, maxf(0.0, g.cash)))
	if pay <= 0.0:
		return 0.0
	SimGame.spend(g, pay, "Rent you still owed")
	Game.extra.owed = owed() - pay
	return pay

## In the morning. {} or what to tell: {title, text}. The car is yours then.
static func morning(g: Dictionary) -> Dictionary:
	if not on() or _lesson() or not stuck(g) or not SimGame.has_room(g):
		return {}
	var who: String = SimGame.with_rng(g, func(r: SimRng) -> String: return r.pick(SimPeople.SELLERS.heir.names))
	var car := _car(g)
	car.merge({"paid": 0, "boughtDay": g.day, "status": "bay", "sellerName": who}, true)
	g.cars.append(car)
	g.stats.bought += 1
	SimPlay.take_slot(g, car)
	var found: float = maxf(0.0, UNDER_THE_SEAT - g.cash)
	if found > 0.0:
		SimGame.earn(g, found, "Found under the seat of the %s" % SimModels.MODELS[car.model].name)
	# Whoever gives it away says what it needs: nobody has to look for that, or buy a tool to find out.
	var needs: Array = car.signs.keys().map(func(f: String) -> String: return SMALL[f])
	return {"title": "Somebody left you a car", "text": "%s has no use for the old %s any more. It stands in your bay, and it costs you nothing.%s\n\n%s says what it needs: %s, and %s. Put that right, sell the car, and you are back in business." % [
		who, SimModels.MODELS[car.model].name, " There was %s under the seat, enough for the parts." % Facts.money(found) if found > 0.0 else "", Facts.first(who), needs[0], needs[1]]}

## A career that had ended goes on.
static func revive(g: Dictionary) -> Dictionary:
	if g.over != "broke" or not on():
		return {}
	g.over = null
	if _lesson(): # its car is gone
		Game.extra.tutorial.on = false
	if g.cash < 0.0:
		Game.extra.owed = -g.cash
		SimGame.earn(g, -g.cash, "The landlord waits for this much")
	return morning(g)

## All that is wrong with it, and you know it.
static func two_small_things(g: Dictionary, r: SimRng, car: Dictionary) -> void:
	var one: String = r.pick(SMALL.keys())
	var two: String = r.pick(SMALL.keys().filter(func(f: String) -> bool: return f != one))
	car.signs = {}
	for f: String in [one, two]:
		car.signs[f] = SimFaults.FAULTS[f].signs.keys()
	SimGame.found(g, car, car.signs.keys(), [])

static func _car(g: Dictionary) -> Dictionary:
	return SimGame.with_rng(g, func(r: SimRng) -> Dictionary:
		var car := SimCar.create(r, "pico", SimGame._uid(g, "c"), 0.4)
		two_small_things(g, r, car)
		var miles := r.whole(236000, 281000)
		car.merge({"year": r.whole(1986, 1989), "miles": miles, "trueMiles": miles}, true) # old and tired: all in all it is worth about a fresh start, so nobody goes broke on purpose
		car.body.merge({"rustLevel": r.between(0.45, 0.55), "cover": 0, "dirt": 0.7, "mismatch": null, "mismatchHex": null, "dents": [{"seed": r.whole(1, 1000000000), "size": 0.2, "out": 0}]}, true)
		car.body.metrics = SimCar.estimate_metrics(car)
		return car)
