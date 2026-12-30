class_name SimOrders
extends RefCounted
## Car orders. Somebody wants a particular car, says what has to be right, and does not care about the rest.
## So the question changes from "what is wrong with it?" to "what is wrong with it that matters to them?"
## This file is the rules for one order. SimGame deals with the money and the calendar.
##
## An order: {id, client, name, model, miles: most miles or null, needs: [area], pay, deposit, until: last day of the offer,
## days: time you get, due: last day once taken, taken, asked: for more, tries}

const TAKE_MAX := 2   # orders you can have on the go
const ORDER_HOURS := 1 # to hand a car over
const OFFER_DAYS := 3
const TRIES := 2
## Less than a car put fully right would fetch: they are paying for the parts they care about, and you skip the rest of the work.
const PAYS := [0.6, 0.72]
const QUIET := 5 # days before the next person asks
const SPOILS := ["rust", "bare", "patchy", "dirt", "dents", "mismatch"]

## What a customer can ask for. `sys` is which faults spoil it.
const AREAS := {
	"engine": {"name": "Engine", "sys": ["engine", "cooling", "ignition", "fuel"]},
	"gears": {"name": "Clutch and gears", "sys": ["drivetrain"]},
	"brakes": {"name": "Brakes", "sys": ["brakes"]},
	"ride": {"name": "Steering and suspension", "sys": ["chassis"]},
	"electric": {"name": "Electrics", "sys": ["electric"]},
	"cabin": {"name": "Inside", "sys": ["cabin"]},
	"exhaust": {"name": "Exhaust", "sys": ["exhaust"]},
	"frame": {"name": "Chassis", "sys": ["structure"]},
	"looks": {"name": "Bodywork"},
	"paint": {"name": "No hidden rust"},
	"miles": {"name": "Honest miles"},
}

## `says` is what they need, `minds` is what they do not care about.
const CLIENTS := {
	"baker": {"id": "baker", "name": "Marguerite Osei", "title": "Bakery", "models": ["loaf"], "needs": ["electric", "brakes"], "odds": 5,
		"look": {"top": "#e6dfcf", "hair": "cap", "bag": false}, "says": "Bread goes out at five in the morning. It has to start, and it has to stop.",
		"minds": "It is dark at five. Nobody will see the rust.", "thanks": "Doors shut, lights work, it stops. Come by for bread."},
	"instructor": {"id": "instructor", "name": "Desmond Achterberg", "title": "Driving school", "models": ["pico"], "needs": ["gears", "brakes"], "odds": 6,
		"look": {"top": "#3d6b8f", "hair": "slick", "bag": true}, "says": "My students are hard on a clutch, and I like to have brakes.",
		"minds": "Dents are part of the job. They will add more.", "thanks": "Lovely clutch. Give it a month."},
	"farm": {"id": "farm", "name": "Wren Halloran", "title": "Goat farm", "models": ["hauler", "quarry"], "needs": ["frame", "gears"], "odds": 5,
		"look": {"top": "#5f7048", "hair": "cap", "bag": false},
		"says": "It pulls hay out of a wet field. The chassis has to be solid and the gears have to go in.",
		"minds": "It will live in a shed with goats. Do not wash it on my account.", "thanks": "Solid. The goats will like it."},
	"film": {"id": "film", "name": "Imre Falk", "title": "Film crew", "models": ["pico", "wagon", "sedan", "nonna"], "needs": ["looks"], "odds": 4,
		"look": {"top": "#24272c", "hair": "bun", "bag": true}, "says": "It is parked in the back of a shot for two days. It has to look right from ten feet.",
		"minds": "If it does not run, we push it. What is under the paint is your business.", "thanks": "From over here it is perfect. Nobody touch it."},
	"courier": {"id": "courier", "name": "Tamsin Reyes", "title": "Courier", "models": ["loaf", "wagon"], "needs": ["engine", "gears"], "miles": 150000, "odds": 5,
		"look": {"top": "#c96a2b", "hair": "short", "bag": true}, "says": "I do three hundred miles a day. Good engine, good clutch, and not worn out already.",
		"minds": "I will never open the back doors with anyone looking.", "thanks": "Good. I have forty parcels waiting."},
	"band": {"id": "band", "name": "Odd Lindqvist", "title": "Touring band", "models": ["loaf", "wagon"], "needs": ["engine", "electric"], "odds": 4,
		"look": {"top": "#7b3f8c", "hair": "bun", "bag": false}, "says": "Eleven shows in fourteen days. It has to get there, and the radio has to work.",
		"minds": "The inside will be ruined by the second night anyway.", "thanks": "It starts! Tell nobody how much we paid."},
	"quiet": {"id": "quiet", "name": "Halina Brandt", "title": "Wants some peace", "models": ["pico", "sedan", "kanzler"], "needs": ["cabin", "exhaust"], "odds": 4,
		"look": {"top": "#a9b7a0", "hair": "short", "bag": true}, "says": "I want to sit somewhere dry and quiet. That is all I want.",
		"minds": "I never go over forty.", "thanks": "Listen to that. Nothing."},
	"rally": {"id": "rally", "name": "Kit Moreno", "title": "Weekend rallying", "models": ["sedan", "sprint"], "needs": ["frame", "engine", "ride"], "odds": 5,
		"look": {"top": "#b5302a", "hair": "cap", "bag": false},
		"says": "Straight chassis, strong engine, tight suspension. It is going sideways through a forest.", "minds": "I will ruin the paint myself.",
		"thanks": "Straight as a ruler. Not for long."},
	"wedding": {"id": "wedding", "name": "Solveig Tran", "title": "Getting married", "models": ["kanzler", "nonna", "magpie"], "needs": ["looks", "electric"], "odds": 5,
		"look": {"top": "#d9c3cf", "hair": "bun", "bag": true}, "says": "It has to look right in the photos and start first time. There is only one first time.",
		"minds": "By Monday it can fall apart.", "thanks": "It is perfect. Do not let my mother drive it."},
	"collector": {"id": "collector", "name": "August Delacroix", "title": "Collector", "models": ["brute", "goshawk"], "needs": ["looks", "paint", "frame"], "miles": 90000,
		"odds": 5, "look": {"top": "#2d3440", "hair": "slick", "bag": false}, "says": "It will stand under a lamp. I bring my own magnet.",
		"minds": "It never has to go anywhere.", "thanks": "Very good. I will not be driving it."},
}

static func offers(g: Dictionary) -> Array:
	return g.orders.filter(func(o: Dictionary) -> bool: return not o.taken)

static func taken(g: Dictionary) -> Array:
	return g.orders.filter(func(o: Dictionary) -> bool: return o.taken)

static func days_left(g: Dictionary, o: Dictionary) -> int:
	return (o.due if o.taken else o.until) - g.day

## The right kind of car, and not too many miles as far as anybody can tell.
static func fits(o: Dictionary, car: Dictionary) -> bool:
	return car.model == o.model and (not o.miles or (car.trueMiles if car.known.miles else car.miles) <= o.miles)

## Nobody asks a stranger for a car. You need a couple of sales first.
static func _known(g: Dictionary) -> bool:
	return (g.stats.sold >= 2 and g.day >= 7) or (g.stats.sold >= 1 and g.day >= 12)

## Somebody new, or null. Pass a client to choose who.
static func new_order(g: Dictionary, r: SimRng, client := "") -> Variant:
	var purse: float = g.cash
	for c: Dictionary in g.cars:
		purse += c.paid
	purse = maxf(1800.0, purse)
	var busy: Array = g.orders.map(func(o: Dictionary) -> String: return o.client)
	var reach := func(m: String) -> bool: return SimModels.MODELS[m].clean * 0.45 <= purse
	var c: Dictionary
	if client:
		c = CLIENTS[client]
	else:
		c = r.weighted(CLIENTS.values(), func(x: Dictionary) -> float: return float(x.odds) if not busy.has(x.id) and x.models.any(reach) else 0.0)
		if busy.has(c.id):
			return null
	var model: String = r.pick(c.models if client else c.models.filter(reach))
	var pay := SimCar.round_money(SimModels.MODELS[model].clean * r.between(PAYS[0], PAYS[1]))
	var miles: Variant = c.miles + r.whole(-2, 3) * 5000 if c.has("miles") else null
	var id := "o%d" % g.nextId
	g.nextId += 1
	return {
		"id": id, "client": c.id, "name": c.name, "model": model, "miles": miles, "needs": c.needs.duplicate(), "pay": pay, "deposit": SimCar.round_money(pay * 0.1),
		"until": g.day + OFFER_DAYS, "days": r.whole(9, 12), "due": null, "taken": false, "asked": false, "tries": 0,
	}

static func _of_area(id: String) -> Array:
	if id == "miles":
		return [SimFaults.FAULTS.clocked]
	var sys: Array = AREAS[id].get("sys", [])
	return SimFaults.REAL.filter(func(f: Dictionary) -> bool: return sys.has(f.sys))

static func _low_body(car: Dictionary) -> Array:
	var least := SimCar.clean_value(car) * 0.02
	return SimCar.body_lines(car).filter(func(l: Dictionary) -> bool: return SPOILS.has(l.id) and -l.amount > least)

## Everything on their list, the mileage included.
static func lines(o: Dictionary) -> Array:
	return o.needs + (["miles"] if o.miles else [])

static func _row(id: String, state: String, why := "", checks := []) -> Dictionary:
	return {"id": id, "name": AREAS[id].name, "state": state, "why": why, "checks": checks}

## Each thing on their list, going only by what you have found out: [{id, name, state, why, checks}].
## state: ok, bad, doubt (something points at it) or unknown. `checks` is what would settle an unknown one.
static func needs(o: Dictionary, car: Dictionary) -> Array:
	return lines(o).map(func(id: String) -> Dictionary: return _need(o, car, id))

static func _need(o: Dictionary, car: Dictionary, id: String) -> Dictionary:
	var k: Dictionary = car.known
	if id == "looks":
		# A repaired panel only counts against it once you have walked round and noticed.
		var walked: bool = k.checks.has("panels")
		for l: Dictionary in _low_body(car):
			if l.id != "mismatch" or walked:
				return _row(id, "bad", l.label)
		return _row(id, "ok") if walked else _row(id, "unknown", "", ["panels"])
	if id == "paint":
		if car.body.metrics.hidden <= 0.012:
			return _row(id, "ok" if k.magnet else "unknown")
		return _row(id, "bad", "Rust under the paint") if k.magnet or car.body.get("covered") else _row(id, "unknown")
	var all := _of_area(id)
	for f: Dictionary in all:
		if k.proven.has(f.id) and SimCar.has_fault(car, f.id):
			return _row(id, "ok") if id == "miles" and car.trueMiles <= o.miles else _row(id, "bad", f.name)
	for s: Dictionary in SimCar.suspicions(car):
		if all.any(func(f: Dictionary) -> bool: return s.causes.has(f.id)):
			return _row(id, "doubt", SimFaults.SYMPTOMS[s.symptom].short)
	# Fine once everything that would give it away has been looked at.
	var todo := []
	for f: Dictionary in all:
		if k.cleared.has(f.id):
			continue
		for s: String in f.signs:
			var c: String = SimFaults.SYMPTOMS[s].check
			if not k.checks.has(c) and not todo.has(c):
				todo.append(c)
	return _row(id, "unknown", "", todo) if todo else _row(id, "ok")

## What the customer finds when they go over the car: {found, missed}, both [{id, fault, label}]. They check their list and nothing else.
static func inspect(o: Dictionary, car: Dictionary, r: SimRng) -> Dictionary:
	var out := {"found": [], "missed": []}
	var put := func(hit: bool, id: String, fault: String, label: String) -> void:
		out["found" if hit else "missed"].append({"id": id, "fault": fault, "label": label})
	for id: String in lines(o):
		if id == "looks":
			var low := _low_body(car)
			if low: # they have eyes
				put.call(true, id, low[0].id, low[0].label)
		elif id == "paint":
			if car.body.metrics.hidden > 0.012:
				put.call(r.chance(0.85), id, "hidden", "Rust under the paint")
		else:
			for f: Dictionary in _of_area(id):
				if SimCar.has_fault(car, f.id) and not (id == "miles" and car.trueMiles <= o.miles):
					put.call(r.chance(0.5 if id == "miles" else 0.8), id, f.id, f.name)
	return out

## Everything wrong with the car that is not on their list. You mention it, and they do not mind.
static func off_list(o: Dictionary, car: Dictionary) -> Array:
	var on := []
	for id: String in lines(o):
		on.append_array(_of_area(id).map(func(f: Dictionary) -> String: return f.id))
	var out: Array = SimCar.real_faults(car).filter(func(f: String) -> bool: return not on.has(f))
	if not o.needs.has("paint"):
		out.append("hidden")
	return out

static func last_try(o: Dictionary) -> bool:
	return o.tries >= TRIES

## Overnight: offers lapse, days run out, and now and then somebody new asks. {missed: [order], fresh: order|null, soon: order|null}
static func night(g: Dictionary, r: SimRng) -> Dictionary:
	var out := {"missed": [], "fresh": null, "soon": null}
	var stay := []
	var lapsed := false
	for o: Dictionary in g.orders:
		if not o.taken and g.day > o.until:
			lapsed = true
		elif o.taken and g.day > o.due:
			out.missed.append(o)
		else:
			stay.append(o)
	if lapsed:
		g.orderNext = maxi(g.orderNext, g.day + 2)
	g.orders = stay
	if _known(g) and g.day >= g.orderNext and not offers(g) and taken(g).size() < TAKE_MAX and (not g.orderNext or r.chance(0.35)):
		var o: Variant = new_order(g, r)
		if o:
			g.orders.append(o)
			g.orderNext = maxi(1, g.orderNext)
			out.fresh = o
	for o: Dictionary in taken(g):
		if o.due - g.day <= 1:
			out.soon = o
			break
	return out
