class_name SimAuction
extends RefCounted
## The auction. Everyone in the room knows one thing about cars, and shows it by when they stop bidding.

const MECH := ["engine", "cooling", "ignition", "fuel", "electric", "drivetrain", "brakes", "exhaust", "chassis"]
const BODY := ["rust", "hidden", "bare", "dents", "mismatch", "patchy", "frameRot", "bentFrame"]
## What anybody can see for themselves, so reading it out changes nothing.
const PLAIN := ["rust", "bare", "dents", "mismatch", "patchy", "dirt"]
## Repairs eat less of an expensive car, so the room bids closer to what those are worth. By tier.
const KEEN := [0.93, 1.04, 1.2, 1.24, 1.24]

## share   what they pay for a healthy one, as a share of its clean value. It already allows for what they cannot see.
## liked   the same for anything fast or old, if they have a soft spot for those
## eye     the kind of trouble they spot by themselves
## listens how far a fault read out loud moves them
## nerve   what a big jump in the price does to their limit
## spite   Rico only: how far past good sense that goes, at worst, when it is you bidding
const BIDDERS := {
	"engines": {"id": "engines", "name": "Nadia Brandt", "title": "Runs an engine shop",
		"tell": "Hears trouble in an engine from across the yard. Never looks at the paint.", "eye": "mech", "about": "how it runs", "share": 0.64,
		"listens": 0.55, "nerve": [0.9, 0.99], "look": {"top": "#2f5d8a", "hair": "bun", "bag": false}},
	"panels": {"id": "panels", "name": "Walt Pruitt", "title": "Does bodywork for a living",
		"tell": "Knocks on every panel and finds the filler. Could not tell you what the engine is doing.", "eye": "body", "about": "the metal", "share": 0.62,
		"listens": 0.6, "nerve": [0.9, 0.99], "look": {"top": "#8a6a3a", "hair": "cap", "bag": false}},
	"dealer": {"id": "dealer", "name": "Cleo Marsh", "title": "Buys for a dealership",
		"tell": "Works from a price list and stops when it says stop. Has not looked at the car.", "eye": null, "about": "the list price", "share": 0.46,
		"listens": 0.45, "nerve": [0.86, 0.96], "look": {"top": "#3b3f4a", "hair": "slick", "bag": true}},
	"heart": {"id": "heart", "name": "Teo Varga", "title": "Falls in love easily",
		"tell": "Wants anything fast or old, and hates losing. Push the price up and Teo pushes back.", "eye": null, "about": "nothing much", "share": 0.44,
		"liked": 0.66, "listens": 0.2, "nerve": [1.03, 1.1], "look": {"top": "#b0432f", "hair": "short", "bag": false}},
	"rival": {"id": "rival", "name": "Rico Valdane", "title": "From the lot across the road", "tell": "Looks at you before every bid.", "eye": null, "about": "you",
		"share": 0.45, "spite": 1.3, "listens": 0.5, "nerve": [1, 1.05], "look": {"top": "#6b3f8c", "hair": "slick", "bag": false}},
}

static func _sees(b: Dictionary, id: String) -> bool:
	if b.eye == "mech":
		return SimFaults.FAULTS.has(id) and MECH.has(SimFaults.FAULTS[id].sys)
	return b.eye == "body" and BODY.has(id)

static func _healthy(b: Dictionary, car: Dictionary, demand: float) -> float:
	var m: Dictionary = SimModels.MODELS[car.model]
	var soft: bool = b.has("liked") and (m.tags.has("fast") or m.tags.has("classic"))
	return SimCar.clean_value(car, demand) * KEEN[m.tier] * (b.liked if soft else b.share)

## The most this bidder will pay for this car. Set when the auction is made up.
static func limit_for(b: Dictionary, car: Dictionary, demand: float, r: SimRng) -> int:
	var v := _healthy(b, car, demand)
	for f: String in SimCar.real_faults(car):
		if _sees(b, f):
			v -= SimCar.fault_drop(car, f) * 0.6
	if b.eye == "body":
		for l: Dictionary in SimCar.body_lines(car, true):
			if _sees(b, l.id):
				v += l.amount * 0.75
	return SimMath.js_round(maxf(SimCar.scrap_value(car) * 0.8, v) * r.between(0.94, 1.06))

static func step_for(price: float) -> int:
	return 50 if price < 1000 else 100 if price < 3000 else 250 if price < 10000 else 500 if price < 40000 else 2500

## Bidding on one car. `purse` is the money Rico walked in with, `spite` how far Rico goes when it is you: see SimRival.rival_at().
## {lot, purse, spite, price, high: null|"you"|bidder, limits, out, count: calls so far, told, over: null|"sold"|"unsold", bids}
static func open_lot(lot: Dictionary, purse := INF, spite: float = BIDDERS.rival.spite) -> Dictionary:
	return {"lot": lot, "purse": purse, "spite": spite, "price": lot.start, "high": null, "limits": lot.limits.duplicate(), "out": [], "count": 0, "told": [], "over": null, "bids": 0}

static func next_price(a: Dictionary) -> int:
	return a.price if a.high == null else a.price + step_for(a.price)

static func _take(a: Dictionary, who: String, price: int) -> Dictionary:
	a.price = price
	a.high = who
	a.count = 0
	a.bids += 1
	return {"type": "bid", "who": who, "price": price}

## One beat of the auctioneer's rhythm: somebody bids, somebody gives up, or the count moves on.
## Returns {type: bid|out|once|twice|sold|unsold, who?, price?, early?}. `early` means an expert saw something.
static func beat(a: Dictionary, r: SimRng) -> Dictionary:
	if a.over:
		return {"type": a.over}
	var next := next_price(a)
	var done := []
	var keen := []
	for id: String in a.limits:
		if id == a.high or a.out.has(id):
			continue
		var top: float = a.limits[id]
		if id == "rival":
			top = minf(a.purse, top * (a.spite if a.high == "you" else 1.0))
		if top >= next:
			keen.append(id)
		elif id != "rival" or a.high == "you":
			# Rico only gives up on a car once it is you who has it. Until then Rico is waiting for you to bid.
			done.append(id)
	if done and (not keen or r.chance(0.5)):
		var who: String = r.pick(done)
		a.out.append(who)
		var b: Variant = BIDDERS.get(who)
		var early: bool = b != null and b.eye != null and a.limits[who] < _healthy(b, a.lot.car, a.lot.get("demand", 1.0)) * 0.78
		return {"type": "out", "who": who, "early": early}
	# Nobody who still wants the car lets the last call go by.
	if keen and (a.count >= 2 or r.chance(0.72)):
		return _take(a, r.pick(keen), next)
	a.count += 1
	if a.count >= 3:
		a.over = "unsold" if a.high == null else "sold"
		return {"type": a.over, "who": a.high, "price": a.price}
	return {"type": "once" if a.count == 1 else "twice"}

## Why you may not bid this much, or "" when you may.
static func _why_not(a: Dictionary, cash: float, price: int) -> String:
	if a.over:
		return "The hammer is down."
	if a.high == "you":
		return "You are already the high bidder."
	return "That would be %s. You have %s." % [SimHaggle.money(price), SimHaggle.money(cash)] if price > cash else ""

static func bid(a: Dictionary, cash: float) -> Dictionary:
	return _yours(a, cash, next_price(a))

static func jump_price(a: Dictionary) -> int:
	var p := next_price(a)
	for i in 3:
		p += step_for(p)
	return p

## Skip ahead. Careful people start to wonder what you know, and one of them takes it personally.
static func jump(a: Dictionary, cash: float, r: SimRng) -> Dictionary:
	var price := jump_price(a)
	if not _why_not(a, cash, price):
		for id: String in a.limits:
			if BIDDERS.has(id) and not a.out.has(id):
				var nerve: Array = BIDDERS[id].nerve
				a.limits[id] = SimMath.js_round(a.limits[id] * r.between(nerve[0], nerve[1]))
	return _yours(a, cash, price)

static func _yours(a: Dictionary, cash: float, price: int) -> Dictionary:
	var why := _why_not(a, cash, price)
	if why:
		return {"ok": false, "why": why}
	var out := {"ok": true}
	out.merge(_take(a, "you", price))
	return out

## Read a proven fault out for the room. Anyone who already knew just shrugs. Returns {ok, moved, knew} with bidder ids.
static func tell(a: Dictionary, card: Dictionary) -> Dictionary:
	if a.over:
		return {"ok": false, "why": "The hammer is down."}
	if card.get("kind") in ["habit", "suspect"]:
		return {"ok": false, "why": "A room wants proof. That is still a guess."}
	if PLAIN.has(card.id):
		return {"ok": false, "why": "They can all see that for themselves."}
	if a.told.has(card.id):
		return {"ok": false, "why": "Everybody heard you the first time."}
	if a.told.size() >= 2:
		return {"ok": false, "why": "The auctioneer has asked you to be quiet."}
	a.told.append(card.id)
	var moved := []
	var knew := []
	for id: String in a.limits:
		if not BIDDERS.has(id) or a.out.has(id):
			continue
		if _sees(BIDDERS[id], card.id):
			knew.append(id)
			continue
		a.limits[id] = SimMath.js_round(a.limits[id] - card.drop * BIDDERS[id].listens)
		moved.append(id)
	return {"ok": true, "moved": moved, "knew": knew}
