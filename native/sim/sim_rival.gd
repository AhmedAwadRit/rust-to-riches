class_name SimRival
extends RefCounted
## Rico Valdane runs the lot across the road. Rico wants the same cars you do, paints over what is wrong with them,
## and remembers how you behave.
##
## g.rival: {heat, cash, eye, lot, ends, shut}
## heat   -60 owes you a favor, 0 does not care, 100 wants you gone
## eye    the listing Rico is going to buy tonight
## lot    cars for sale across the road, in the same shape as a listing in the paper
## ends   last day of the closing sale       shut  the day Rico is back

const RIVAL := "Rico Valdane"
const LOT_MAX := 3 # room for this many before Rico stops buying from the paper
const BUFFER := 300 # Rico keeps a little back for the rent, unless you make Rico angry at an auction
const RENT := 450
const AWAY := 7
const PITCH := ["One careful owner. Probably.", "Fresh paint, priced to move.", "Looks like new from here.", "No questions, no problems."]

static func new_rival() -> Dictionary:
	return {"heat": 0, "cash": 3500, "eye": null, "lot": [], "ends": null, "shut": null}

## feud, sore, cool or friend
static func mood(g: Dictionary) -> String:
	var heat: float = g.rival.heat
	return "feud" if heat >= 50 else "sore" if heat >= 20 else "cool" if heat > -15 else "friend"

## Nobody opens a lot across the road until there is somebody worth competing with, or until day 10.
static func arrived(g: Dictionary) -> bool:
	return g.rival.lot.size() > 0 or g.day >= 10 or (g.day >= 5 and g.stats.sold > 0)

static func trading(g: Dictionary) -> bool:
	return arrived(g) and not g.rival.shut and not g.rival.ends

static func anger(g: Dictionary, n: float) -> void:
	g.rival.heat = clampf(g.rival.heat + n, -60, 100)

## About what you have, a bit ahead of you. Anything over that goes on watches and boat payments.
static func _means(g: Dictionary) -> float:
	var have: float = g.cash
	for c: Dictionary in g.cars:
		have += c.get("paid", 0)
	return maxf(3500.0, have * 0.7)

# ---------- the lot across the road ----------

## A car arrives. Rust goes under paint, and unless you saw it before that, you would not know.
## A car with a `body.map` has a real surface, measured, so its numbers are left alone.
static func take_in(g: Dictionary, r: SimRng, car: Dictionary, cost: float, seen := false) -> Dictionary:
	var v: Dictionary = g.rival
	var b: Dictionary = car.body
	v.cash -= cost
	if not b.get("map"):
		b.cover = maxf(b.cover, 0.9)
		b.dirt = 0.03
		b.metrics = SimCar.estimate_metrics(car)
	if seen:
		car.known.magnet = true
	car.merge({"spent": 0, "hours": 0, "disclosed": [], "price": null, "slot": null, "status": "rival"}, true)
	var knows: Array = SimCar.real_faults(car).filter(func(_f: String) -> bool: return r.chance(0.7))
	var looks: float = SimCar.appraise(car).value
	var believed: float = SimCar.appraise(car, {"faults": knows, "hidden": true}).value
	var ask := SimCar.round_money(maxf(cost * 1.3, looks * r.between(1.0, 1.12)))
	var id := "r%d" % g.nextId
	g.nextId += 1
	var l := {
		"id": id, "car": car, "seller": "rico", "sellerName": RIVAL, "ask": ask, "reserve": clampf(maxf(cost * 1.06, believed), ask * 0.5, ask * 0.92), "knows": knows,
		"ad": [r.pick(PITCH)], "minutes": 26, "left": null, "days": 99, "place": "lot", "rico": true, "day": g.day, "before": seen, "seen": seen, "burned": false, "cold": 0, "dead": false,
	}
	v.lot.append(l)
	return l

## What you could truthfully tell somebody about one of Rico's cars, worst first: [{id, label, drop}].
static func dirt_on(l: Dictionary) -> Array:
	var car: Dictionary = l.car
	var out := []
	for f: String in car.known.proven:
		if not SimFaults.FAULTS[f].benign and SimCar.has_fault(car, f):
			out.append({"id": f, "label": SimFaults.FAULTS[f].name, "drop": SimCar.fault_drop(car, f)})
	if car.known.magnet and car.body.metrics.hidden > 0.012:
		out.append({"id": "hidden", "label": "Rust under the paint", "drop": SimCar.clean_value(car) * 0.2})
	return SimMath.sorted_by(out, func(x: Dictionary) -> float: return x.drop, true)

## A car over there that would stop somebody paying your price for this one, or null.
static func rival_offer(g: Dictionary, car: Dictionary) -> Variant:
	if not trading(g) or mood(g) == "friend":
		return null
	var tags: Array = SimModels.MODELS[car.model].tags
	var clean := SimCar.clean_value(car)
	var price: float = car.price if car.get("price") != null else INF
	var close: Array = g.rival.lot.filter(func(l: Dictionary) -> bool:
		if l.burned or l.ask >= price * 1.12:
			return false
		if l.car.model == car.model:
			return true
		var its := SimCar.clean_value(l.car)
		return SimMath.overlap(SimModels.MODELS[l.car.model].tags, tags) and its > clean * 0.55 and its < clean * 1.8)
	return SimMath.sorted_by(close, func(l: Dictionary) -> float: return l.ask)[0] if close else null

## "Rico has one for less." A finding for a buyer, or null.
static func rival_finding(g: Dictionary, r: SimRng, car: Dictionary, most: float) -> Variant:
	var l: Variant = rival_offer(g, car)
	if l == null or not r.chance(0.3 + g.rival.heat / 200.0):
		return null
	var what := "%s for %s" % [SimModels.MODELS[l.car.model].name, SimHaggle.money(l.ask)]
	return {
		"id": "rival", "fault": "rival", "rival": l.id, "label": "Rico has a " + what, "line": "Rico across the road has a %s." % what,
		"drop": most * clampf(0.05 + (1.0 - l.ask / most) * 0.3, 0.04, 0.13), "benign": false,
	}

## You told a buyer the truth about one of Rico's cars. Word travels.
static func burn(g: Dictionary, id: Variant) -> void:
	var l: Variant = SimMath.by_id(g.rival.lot, id)
	if l:
		l.burned = true
	anger(g, 12)

# ---------- overnight ----------

## {took: {id, name, seen}, sold: {id, name, price, mine}, tip: {id, fault, name}, closing, closed, back}
static func night(g: Dictionary, r: SimRng) -> Dictionary:
	var v: Dictionary = g.rival
	var out := {"took": null, "sold": null, "tip": null, "closing": false, "closed": false, "back": false}
	if not arrived(g):
		return out
	v.heat = maxf(0.0, v.heat - 1.5) if v.heat > 0 else minf(0.0, v.heat + 0.5)
	if v.shut:
		if g.day < v.shut:
			return out
		v.shut = null
		v.heat *= 0.5
		v.cash = SimMath.js_round(_means(g))
		out.back = true
	if v.ends and g.day > v.ends:
		v.lot = []
		v.eye = null
		v.ends = null
		v.shut = g.day + AWAY
		out.closed = true
		return out
	for l: Dictionary in v.lot.duplicate():
		var age: float = g.day - l.day
		if age < 2 or not r.chance((0.04 if l.burned else 0.15) + age * 0.02 + (0.15 if v.ends else 0.0)):
			continue
		v.lot = SimMath.without(v.lot, l)
		v.cash += SimMath.js_round(l.ask * 0.8)
		out.sold = {"id": l.car.id, "name": SimModels.label(l.car), "price": l.ask, "mine": l.car.paid > 0}
	if (int(g.day) - 1) % 7 == 0:
		v.cash -= RENT
	var spare: float = v.cash - _means(g)
	if spare > 0:
		v.cash -= SimMath.js_round(spare * 0.3)
	var wanted: Variant = SimMath.by_id(g.listings, v.eye)
	v.eye = null
	if wanted and not wanted.dead:
		g.listings = SimMath.without(g.listings, wanted)
		take_in(g, r, wanted.car, SimCar.round_money(wanted.reserve * 1.04), wanted.seen)
		out.took = {"id": wanted.car.id, "name": SimModels.label(wanted.car), "seen": wanted.seen}
	if v.cash < 0 and not v.ends:
		v.ends = g.day + 2
		out.closing = true
		for x: Dictionary in v.lot:
			x.ask = SimCar.round_money(minf(x.ask, maxf(SimCar.scrap_value(x.car), SimCar.true_worth(x.car).value * 0.85)))
			x.reserve = x.ask * 0.82
	return out

## Once the new paper is out, Rico picks one. You get the whole day to do something about it.
static func eyes(g: Dictionary, r: SimRng, out: Dictionary) -> void:
	var v: Dictionary = g.rival
	if not trading(g):
		return
	var most: float = maxf(700.0, g.cash) * 1.15
	var pal := mood(g) == "friend"
	if pal and r.chance(0.3):
		var bad := []
		for l: Dictionary in g.listings:
			if l.get("tip"):
				continue
			var real: Array = SimCar.real_faults(l.car).filter(func(f: String) -> bool: return f != "seats" and not l.car.known.proven.has(f))
			if real:
				bad.append({"l": l, "f": SimMath.sorted_by(real, func(f: String) -> float: return SimCar.fault_drop(l.car, f), true)[0]})
		if bad:
			var x: Dictionary = r.pick(bad)
			x.l.car.known.proven.append(x.f)
			x.l.car.known.cleared.erase(x.f)
			x.l.tip = x.f
			out.tip = {"id": x.l.id, "fault": x.f, "name": SimModels.label(x.l.car)}
	if v.lot.size() >= LOT_MAX or not r.chance(clampf(0.42 + v.heat / 200.0, 0.2, 0.9)):
		return
	# Rico goes for the margin. An angry Rico goes for whatever you have been to see.
	# Two cars you can afford are always left alone.
	var best := 0.0
	var pick: Variant = null
	for l: Dictionary in g.listings:
		var others: int = g.listings.filter(func(x: Dictionary) -> bool: return not is_same(x, l) and x.ask <= most).size()
		if l.reserve * 1.04 > v.cash - BUFFER or others < 2 or (pal and l.seen):
			continue
		var score: float = (SimCar.clean_value(l.car) * 0.8 - l.reserve) * (2.5 if l.seen and v.heat >= 20 else 1.0) * r.between(0.6, 1.4)
		if score > best:
			best = score
			pick = l.id
	if pick != null:
		v.eye = pick

# ---------- the auction ----------

## Rico turns up when there is money to spend, and always when there is a score to settle.
static func at_auction(g: Dictionary, r: SimRng) -> bool:
	return trading(g) and g.rival.cash > 900 and (g.rival.heat >= 20 or r.chance(0.45))

## What Rico brings to a lot: the money left, and how far Rico will go to stop you. No feud, no spite.
static func rival_at(g: Dictionary) -> Dictionary:
	return {"purse": g.rival.cash, "spite": clampf(1.0 + g.rival.heat / 200.0, 1.0, 1.3)}

static func rival_wins(g: Dictionary, r: SimRng, lot: Dictionary, price: float) -> Dictionary:
	return take_in(g, r, lot.car, price, lot.car.known.checks.size() > 0)
