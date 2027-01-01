class_name SimGame
extends RefCounted
## The garage business: days, money, cars coming in and going out. Everything that changes a saved game goes through here.
##
## `g` is the whole game as one plain Dictionary, with the same keys as the browser game, so it saves as JSON:
## {v, seed, rng, nextId, day, used, cash, rep, tools, bay, cars, listings, auction, rival, orders, orderNext, notes, visits,
##  comebacks, mail, news, stats, ledger, ownsLot, over, tips}
## Actions answer {ok, why, ...}. When ok is false nothing happened, and `why` is a sentence for the player.

const DAY_HOURS := 10
const VISIT_HOURS := 2
const BUYER_HOURS := 1
const RIVAL_HOURS := 1 # it is only across the road
const RENT_EVERY := 7
const BAYS := [
	{"bays": 1, "rent": 260, "name": "One bay"},
	{"bays": 2, "rent": 420, "price": 2800, "name": "Two bays"},
	{"bays": 3, "rent": 650, "price": 9000, "name": "Three bays"},
	{"bays": 4, "rent": 1100, "price": 26000, "name": "Four bays and a showroom window"},
]
const LOT_PRICE := 100000 # buying the whole place outright is the ending
const RANKS := [
	[0, "Tire kicker"], [2500, "Driveway dealer"], [9000, "Known at the auction"], [25000, "Proper trader"],
	[70000, "Has people for that"], [150000, "Rust baron"],
]
const NEWS := [
	{"text": "Fuel jumps nine cents. Small cars gone by lunchtime.", "tags": {"small": 1.2, "work": 0.92}},
	{"text": "New estates going up on the east side. Contractors want anything with a bed.", "tags": {"work": 1.22}},
	{"text": "School starts Monday. Parents counting seat belts.", "tags": {"family": 1.2}},
	{"text": "Street racing film breaks box office record.", "tags": {"fast": 1.18}},
	{"text": "Auction house reports a run on old metal.", "tags": {"classic": 1.2}},
	{"text": "Insurance goes up for anything quick.", "tags": {"fast": 0.86, "family": 1.05}},
	{"text": "Nothing much happened. The paper printed a crossword.", "tags": {}},
	{"text": "Salt trucks out early. Everybody checking their wheel arches.", "tags": {"cheap": 0.9, "work": 1.08}},
	{"text": "Tax refunds land this week.", "tags": {"cheap": 1.15, "small": 1.05}},
]

# ---------- lifecycle ----------

static func new_game(seed_value: int) -> Dictionary:
	var g := {
		"v": 1, "seed": seed_value, "rng": seed_value, "nextId": 1, "day": 1, "used": 0, "cash": 1500, "rep": 40,
		"tools": ["magnet"], "bay": 0, "cars": [], "listings": [], "auction": null, "rival": SimRival.new_rival(), "orders": [], "orderNext": 0, "notes": {}, "visits": [], "comebacks": [], "mail": [],
		"news": {"text": "Local paper: a new name has taken the lease on the corner garage.", "tags": {}},
		"stats": {"bought": 0, "sold": 0, "profit": 0, "best": null, "lies": 0, "honest": 0}, "ledger": [], "ownsLot": false, "over": null, "tips": {},
	}
	var r := SimRng.of(g)
	g.listings.append(_starter_listing(g, r))
	_refresh_listings(g, r, 5)
	r.keep(g)
	return g

## Run something that needs chance on the saved generator: with_rng(g, func(r): return SimHaggle.open_buy(r, p, l, l.car))
static func with_rng(g: Dictionary, fn: Callable) -> Variant:
	var r := SimRng.of(g)
	var out: Variant = fn.call(r)
	r.keep(g)
	return out

static func rank_of(g: Dictionary) -> String:
	var name: String = RANKS[0][1]
	for x: Array in RANKS:
		if g.stats.profit >= x[0]:
			name = x[1]
	return name

## How much today's news moves the price of this model.
static func demand_for(g: Dictionary, model: String) -> float:
	var n := 1.0
	for t: String in SimModels.MODELS[model].tags:
		n *= g.news.tags.get(t, 1)
	return n

static func hours_left(g: Dictionary) -> float:
	return maxf(0.0, DAY_HOURS - g.used)

static func spend(g: Dictionary, amount: float, why: String) -> void:
	g.cash -= amount
	g.ledger.append({"day": g.day, "amount": -SimMath.js_round(amount), "why": why})

static func earn(g: Dictionary, amount: float, why: String) -> void:
	g.cash += amount
	g.ledger.append({"day": g.day, "amount": SimMath.js_round(amount), "why": why})

static func bay_info(g: Dictionary) -> Dictionary:
	return BAYS[int(g.bay)]

static func has_room(g: Dictionary) -> bool:
	return g.cars.size() < bay_info(g).bays

static func net_worth(g: Dictionary) -> float:
	var n: float = g.cash
	for c: Dictionary in g.cars:
		n += SimCar.true_worth(c).value
	return n

static func _uid(g: Dictionary, prefix: String) -> String:
	var id := "%s%d" % [prefix, g.nextId]
	g.nextId += 1
	return id

static func _no(why: String) -> Dictionary:
	return {"ok": false, "why": why}

# ---------- finding cars ----------

## How likely a kind of car is to turn up, given what you are worth. The supercar waits until you could dream of it.
static func _tier_weight(g: Dictionary, m: Dictionary) -> float:
	var worth: float = g.cash
	for c: Dictionary in g.cars:
		worth += c.paid
	var reach := 0.4 if worth < 3000 else 1.2 if worth < 9000 else 2.0 if worth < 22000 else 3.0 if worth < 55000 else 4.0
	var gap: float = m.tier - reach
	if m.tier == 4 and worth < 45000:
		return 0.0
	return exp(-(gap * 1.6 if gap > 0 else -gap * 0.55))

## What you can roughly afford. The paper and the auction both keep most cars under this.
static func _reach(g: Dictionary, least := 700.0) -> float:
	return maxf(least, g.cash)

static func _make_listing(g: Dictionary, r: SimRng, model := "") -> Dictionary:
	var m: Dictionary = SimModels.MODELS[model] if model else r.weighted(SimModels.LIST, func(x: Dictionary) -> float: return _tier_weight(g, x))
	var p: Dictionary = r.weighted(SimPeople.SELLERS.values(), func(s: Dictionary) -> float: return s.odds)
	var rough := clampf(r.between(0.2, 1) + (0.2 if p.id == "farmer" else 0.0) - (0.12 if p.id == "commuter" else 0.0), 0.12, 1.0)
	var car := SimCar.create(r, m.id, _uid(g, "c"), rough)
	var knows: Array = car.signs.keys().filter(func(_f: String) -> bool: return r.chance(p.knows))
	var worth := func(f: String) -> bool: return not SimFaults.FAULTS[f].benign
	var believed: float = SimCar.appraise(car, {"faults": knows.filter(worth), "hidden": p.id == "trader", "demand": demand_for(g, m.id)}).value
	# Even a wreck has parts in it, so nobody lets one go for less than its scrap and spares.
	var reserve := maxf(SimCar.clean_value(car) * r.between(0.12, 0.18), believed * p.greed * r.between(0.9, 1.06))
	var ask := SimCar.round_money(reserve * p.markup * r.between(0.94, 1.08))
	# Ads admit to what the seller knows and is honest enough to hint at.
	var ad: Array = knows.filter(func(f: String) -> bool: return worth.call(f) and r.chance(0.35 + p.honest * 0.5)).slice(0, 2).map(func(f: String) -> String: return SimFaults.FAULTS[f].ad)
	if SimCar.has_fault(car, "clocked") and p.honest < 0.6:
		ad.push_front(SimFaults.FAULTS.clocked.ad)
	var id := _uid(g, "l")
	var who: String = r.pick(p.names)
	ad.push_front(r.pick(p.ad))
	return {
		"id": id, "car": car, "seller": p.id, "sellerName": who, "ask": ask, "reserve": reserve, "knows": knows,
		"ad": ad, "minutes": p.minutes + r.whole(-4, 4), "left": null, "days": r.whole(2, 4), "place": "barn" if p.id == "farmer" else "lot" if p.id == "trader" else "street",
		"seen": false, "dead": false,
	}

## The first car in the first paper. Two honest faults: one you can see outright, and one that takes a second look to pin down.
static func _starter_listing(g: Dictionary, r: SimRng) -> Dictionary:
	var car := SimCar.create(r, "pico", _uid(g, "c"), 0.35)
	var miles := r.whole(88000, 112000)
	car.merge({"miles": miles, "trueMiles": miles, "signs": {"tires": ["baldTires"], "rockerGasket": ["oilyBlock"]}}, true)
	car.body.merge({"rustLevel": r.between(0.38, 0.5), "cover": 0, "dirt": 0.6, "mismatch": null, "mismatchHex": null, "dents": [{"seed": r.whole(1, 1000000000), "size": 0.22, "out": 0}]}, true)
	car.body.metrics = SimCar.estimate_metrics(car)
	var ask := SimCar.round_money(r.between(980, 1070))
	return {
		"id": _uid(g, "l"), "car": car, "seller": "heir", "sellerName": r.pick(SimPeople.SELLERS.heir.names), "ask": ask, "reserve": ask * 0.74, "knows": [],
		"ad": ["Belonged to my uncle.", "It runs. I just want it gone by the weekend."], "minutes": 60, "left": null, "days": 6, "place": "street", "seen": false, "dead": false, "starter": true,
	}

## Where somebody is with their first flip, so the game can say what comes next: {done: [5 yes or no], now: step}. Null once a car is sold.
## Steps: go and see one, buy it, work on it, put it up for sale, agree on a price.
static func first_flip(g: Dictionary) -> Variant:
	if g.stats.sold > 0:
		return null
	var own: bool = g.cars.size() > 0
	var sale: bool = g.cars.any(func(c: Dictionary) -> bool: return c.get("status") == "sale")
	var seen: bool = own or g.listings.any(func(l: Dictionary) -> bool: return l.seen)
	var done := [seen, own, sale or g.cars.any(func(c: Dictionary) -> bool: return c.hours > 0 or c.spent > 0), sale, false]
	return {"done": done, "now": done.find(false) if own else 1 if seen else 0}

static func _refresh_listings(g: Dictionary, r: SimRng, n: int) -> void:
	var stay := []
	for l: Dictionary in g.listings:
		if l.dead:
			continue
		l.days -= 1
		if l.days > 0:
			stay.append(l)
	g.listings = stay
	var most := _reach(g) * 1.15
	for guard in 400:
		if g.listings.size() >= n:
			break
		var l := _make_listing(g, r)
		var dear: int = g.listings.filter(func(x: Dictionary) -> bool: return x.ask > most).size()
		# Always keep most of the page within reach. A page of cars you cannot buy is a dead turn.
		if l.ask > most and dear >= 2:
			continue
		g.listings.append(l)

## While somebody is waiting for a car, one of that kind turns up in the paper more often than luck would have it.
static func _scout(g: Dictionary, r: SimRng) -> void:
	for o: Dictionary in SimOrders.taken(g):
		var about: Array = g.cars + g.listings.map(func(l: Dictionary) -> Dictionary: return l.car)
		if about.any(func(c: Dictionary) -> bool: return SimOrders.fits(o, c)) or not r.chance(0.5):
			continue
		for i in 40:
			var l := _make_listing(g, r, o.model)
			if l.ask <= _reach(g) * 1.1 and SimOrders.fits(o, l.car):
				l.days = maxi(3, l.days)
				g.listings.append(l)
				break

# ---------- the auction ----------

const AUCTION_HOURS := 3
const AUCTION_EVERY := 5
const AUCTION_FIRST := 9 # once you know what a car is worth
const AUCTION_MINUTES := 20 # to look at all four cars, however you want to split it

## Days until the next one. 0 means today.
static func auction_in(g: Dictionary) -> int:
	return 0 if g.get("auction") else maxi(AUCTION_FIRST - g.day, AUCTION_EVERY - ((int(g.day) + 1) % AUCTION_EVERY))

static func _roll_auction(g: Dictionary, r: SimRng) -> Dictionary:
	var crowd := r.shuffle(SimAuction.BIDDERS.keys().filter(func(id: String) -> bool: return id != "rival")).slice(0, 3)
	var lots := []
	var guard := 0
	if SimRival.at_auction(g, r):
		crowd[2] = "rival"
	while lots.size() < 4:
		guard += 1
		var m: Dictionary = r.weighted(SimModels.LIST, func(x: Dictionary) -> float:
			return _tier_weight(g, x) * pow(0.12, lots.filter(func(l: Dictionary) -> bool: return l.car.model == x.id).size()))
		var demand := demand_for(g, m.id)
		var car := SimCar.create(r, m.id, _uid(g, "c"), r.between(0.45, 1))
		var limits := {}
		for id: String in crowd:
			limits[id] = SimAuction.limit_for(SimAuction.BIDDERS[id], car, demand, r)
		# The room sets the price, so leave out cars the room would push past what you could ever pay.
		var sorted := limits.values()
		sorted.sort()
		var dear: bool = sorted[-2] > _reach(g, 900.0) * 0.95
		if dear and guard < 60 and lots.any(func(l: Dictionary) -> bool: return l.dear):
			continue
		var start := maxi(SimAuction.step_for(0) * 2, SimMath.js_round(sorted[-1] * r.between(0.3, 0.5) / 50.0) * 50)
		lots.append({"id": _uid(g, "a"), "car": car, "limits": limits, "demand": demand, "start": start, "dear": dear, "done": null, "price": null})
	return {"day": g.day, "crowd": crowd, "lots": lots, "left": AUCTION_MINUTES, "entered": false, "at": 0}

## Going in costs three hours, once.
static func enter_auction(g: Dictionary) -> Dictionary:
	var a: Variant = g.get("auction")
	if not a:
		return _no("There is no auction today.")
	if not a.entered:
		if hours_left(g) < AUCTION_HOURS:
			return _no("Not enough of the day left. It takes three hours.")
		g.used += AUCTION_HOURS
		a.entered = true
	return {"ok": true, "auction": a}

static func check_lot(g: Dictionary, lot: Dictionary, check_id: String) -> Dictionary:
	var a: Dictionary = g.auction
	var least := SimNotebook.minutes(g, lot.car, check_id)
	if a.left < least:
		return _no("No time for that. They are about to start.")
	a.left -= least
	return _look(g, lot.car, check_id)

static func buy_lot_car(g: Dictionary, lot: Dictionary, price: int) -> Dictionary:
	var res := buy(g, {"car": lot.car, "sellerName": "the auction"}, price)
	if res.ok:
		lot.done = "you"
		lot.price = price
	return res

# ---------- going to see one ----------

## A car in the paper or on Rico's lot, by id. Null when it is gone.
static func find_listing(g: Dictionary, id: Variant) -> Variant:
	var l: Variant = SimMath.by_id(g.listings, id)
	return l if l else SimMath.by_id(g.rival.lot, id)

static func start_visit(g: Dictionary, id: String) -> Dictionary:
	var l: Variant = find_listing(g, id)
	if l == null:
		return _no("That car is gone.")
	var rico: bool = l.get("rico", false)
	var hours := RIVAL_HOURS if rico else VISIT_HOURS
	if l.get("cold") == g.day:
		return _no("Rico is not talking to you today.")
	if hours_left(g) < hours:
		return _no("Too late. Rico has locked up." if rico else "Not enough of the day left to drive out there.")
	g.used += hours
	if l.left == null:
		l.left = l.minutes
	l.seen = true
	SimNotebook.meet(g, l.car)
	return {"ok": true, "listing": l}

## Look at something, and write down anything it teaches you about this kind of car.
static func _look(g: Dictionary, car: Dictionary, check_id: String) -> Dictionary:
	var out := {"ok": true}
	out.merge(SimCar.run_check(car, check_id))
	out.learned = SimNotebook.learn(g, car)
	return out

static func can_check(g: Dictionary, check_id: String) -> bool:
	var c: Dictionary = SimFaults.CHECKS[check_id]
	return not c.has("tool") or g.tools.has(c.tool)

## A check at the seller's. Costs minutes of their patience. Returns {ok, seen, proven, cleared, learned}.
static func check_listing(g: Dictionary, l: Dictionary, check_id: String) -> Dictionary:
	var least := SimNotebook.minutes(g, l.car, check_id)
	if l.left < least:
		return _no("%s is checking the time. No patience left for that." % l.sellerName.get_slice(" ", 0))
	l.left -= least
	return _look(g, l.car, check_id)

## `snatched` is true when it was the car Rico had marked.
static func buy(g: Dictionary, l: Dictionary, price: int) -> Dictionary:
	if price > g.cash:
		return _no("You have %s." % SimHaggle.money(g.cash))
	if not has_room(g):
		return _no("No free bay to put it in.")
	var car: Dictionary = l.car
	spend(g, price, "Bought " + SimModels.full_name(car))
	car.merge({"paid": price, "boughtDay": g.day, "status": "bay", "sellerName": l.sellerName}, true)
	g.cars.append(car)
	g.listings = SimMath.without(g.listings, l)
	g.stats.bought += 1
	if l.get("rico", false):
		g.rival.lot = SimMath.without(g.rival.lot, l)
		g.rival.cash += price
		SimRival.anger(g, -8)
	var snatched: bool = l.has("id") and g.rival.eye == l.id
	if snatched:
		g.rival.eye = null
		SimRival.anger(g, 9)
	return {"ok": true, "car": car, "snatched": snatched}

# ---------- workshop ----------

const SHOP_CHECK_HOURS := 0.2
## Buyers who know the model ask about its weak spots, and pay for a receipt that says it is done.
const WEAK_BONUS := 0.35
## dud: chance the part is no good. bonus: share of its price a buyer pays back for the receipt.
const SOURCES := {
	"scrap": {"id": "scrap", "name": "Junkyard", "dud": 0.28, "extraHours": 1, "bonus": 0, "note": "Cheap. One in four is as bad as yours."},
	"new": {"id": "new", "name": "Aftermarket", "dud": 0.03, "extraHours": 0, "bonus": 0.1, "note": "Fine. Nobody will ask."},
	"oem": {"id": "oem", "name": "Factory part", "dud": 0, "extraHours": 0, "bonus": 0.75, "note": "Comes with a receipt buyers will pay for."},
}
## per: hours for one percent of the body. cost: money for one percent, times the model's part price. radius: meters.
const BODY_TOOLS := {
	"washer": {"id": "washer", "name": "Pressure washer", "per": 0.012, "cost": 0, "radius": 0.34, "note": "Dirt hides rust. Start here."},
	"grinder": {"id": "grinder", "name": "Grinder", "per": 0.1, "cost": 0, "radius": 0.13, "note": "Takes rust and paint down to clean metal."},
	"primer": {"id": "primer", "name": "Primer", "per": 0.025, "cost": 0.5, "radius": 0.26, "note": "Seals bare metal. Skip it and rust comes back."},
	"paint": {"id": "paint", "name": "Spray gun", "per": 0.03, "cost": 1.5, "radius": 0.24, "note": "Covers anything. Anything at all."},
	"dent": {"id": "dent", "name": "Dent puller", "per": 0, "cost": 0, "radius": 0, "note": "Hold on a dent until it pops."},
}

## The same checks on your own car. They cost a little of the day instead of somebody's patience.
static func check_own(g: Dictionary, car: Dictionary, check_id: String) -> Dictionary:
	if hours_left(g) < SHOP_CHECK_HOURS:
		return _no("The day is over.")
	g.used += SHOP_CHECK_HOURS
	return _look(g, car, check_id)

## You took something apart and saw for yourself. `proven` and `cleared` are fault ids; the ones that are not true of this car are ignored.
## Answers like a check, with only what is new: {ok, seen, proven, cleared, learned}.
static func found(g: Dictionary, car: Dictionary, proven: Array, cleared: Array) -> Dictionary:
	var k: Dictionary = car.known
	var out := {"ok": true, "seen": [], "proven": [], "cleared": []}
	for f: String in proven:
		if SimFaults.FAULTS.has(f) and SimCar.has_fault(car, f) and not k.proven.has(f):
			k.proven.append(f)
			k.cleared.erase(f)
			out.proven.append(f)
	for f: String in cleared:
		if SimFaults.FAULTS.has(f) and not SimCar.has_fault(car, f) and not k.cleared.has(f):
			k.cleared.append(f)
			k.proven.erase(f)
			out.cleared.append(f)
	out.learned = SimNotebook.learn(g, car)
	return out

static func receipt_for(car: Dictionary, id: String, source: String, cost: float) -> int:
	var bonus: float = SOURCES[source].bonus
	return SimMath.js_round(cost * (bonus + (WEAK_BONUS if SimNotebook.is_weak(car.model, id) else 0.0))) if bonus else 0

## `care` 0..1 is how well the bolts were done. Careful work is faster, sloppy work costs time.
static func fit_hours(id: String, source: String, care := 0.6, g := {}) -> float:
	return SimFaults.FAULTS[id].hours * (1.2 - 0.4 * care) * (0.67 if g.get("tools", []).has("airTools") else 1.0) + SOURCES[source].extraHours

## Fit a new part. Returns {ok, cost, hours, over: hours past closing}. Whether it worked is for the player to find out.
## `done` is for work done by hand, where the part was bought and the bolts turned before the rules hear about it:
##   done.cost    what the part cost when it was bought. It counts for the receipt, but no money moves, not in car.spent either.
##   done.hours   hours to add instead of fit_hours(). The work is done, so it does not matter that the day is over.
static func fit_part(g: Dictionary, car: Dictionary, id: String, source: String, care := 0.6, done := {}) -> Dictionary:
	var f: Dictionary = SimFaults.FAULTS[id]
	if not f.fixable:
		return _no("Nothing to fit. That one stays with the car.")
	var paid: bool = done.has("cost")
	var cost: int = done.cost if paid else SimCar.part_cost(car, id, source)
	var hours: float = done.hours if done.has("hours") else fit_hours(id, source, care, g)
	if not paid and cost > g.cash:
		return _no("The part is %s. You have %s." % [SimHaggle.money(cost), SimHaggle.money(g.cash)])
	if not done.has("hours") and hours_left(g) <= 0:
		return _no("The day is over.")
	# Long jobs run past closing and eat into tomorrow.
	g.used += hours
	if not paid:
		spend(g, cost, "%s for the %s" % [f.part, SimModels.MODELS[car.model].name])
		car.spent += cost
	car.hours += hours
	# Whoever fits a part by hand works on it for minutes. A new one is good then: nobody tells you about the one in thirty that is not, and it looked like a mistake in the game.
	var bad: float = 0.0 if paid and source == "new" else SOURCES[source].dud
	var dud: bool = with_rng(g, func(r: SimRng) -> bool: return r.chance(bad + (0.12 if care < 0.25 else 0.0)))
	if not dud:
		car.signs.erase(id)
	# Whatever you just changed, you have to look again to know if it worked.
	_look_again(car, id)
	car.known.fitted[id] = {"source": source, "day": g.day}
	if not f.benign:
		car.receipts.append({"id": id, "part": f.part, "source": source, "bonus": receipt_for(car, id, source, cost)})
	return {"ok": true, "cost": cost, "hours": hours, "over": maxf(0.0, g.used - DAY_HOURS)}

## A fault your own hands have made: something you put back has worked loose. The notes on it are worth nothing any more. False if it had it already.
static func came_loose(g: Dictionary, car: Dictionary, id: String) -> bool:
	if car.signs.has(id) or not SimFaults.FAULTS.has(id):
		return false
	car.signs[id] = with_rng(g, func(r: SimRng) -> Array: return SimCar._show(r, SimFaults.FAULTS[id]))
	_look_again(car, id)
	return true

## And put right again by doing the work properly. No part, no receipt.
static func set_right(car: Dictionary, id: String) -> void:
	car.signs.erase(id)
	_look_again(car, id)

static func _look_again(car: Dictionary, id: String) -> void:
	var shows: Dictionary = SimFaults.FAULTS[id].signs
	var k: Dictionary = car.known
	k.proven = SimMath.without(k.proven, id)
	k.cleared = SimMath.without(k.cleared, id)
	k.seen = k.seen.filter(func(s: String) -> bool: return not shows.has(s))
	k.checks = k.checks.filter(func(c: String) -> bool: return not SimMath.overlap(SimFaults.CHECKS[c].shows, shows.keys()))

## Pay for body work. `pct` is the percentage of the body the stroke actually changed.
static func body_work(g: Dictionary, car: Dictionary, tool: String, pct: float) -> Dictionary:
	var t: Dictionary = BODY_TOOLS[tool]
	var quick: bool = g.tools.has("sander") if tool == "grinder" else g.tools.has("booth") if tool in ["paint", "primer"] else false
	var hours: float = pct * t.per * (0.5 if quick else 1.0)
	var cost: float = pct * t.cost * SimModels.MODELS[car.model].parts
	g.used += hours
	car.hours += hours
	if cost:
		g.cash -= cost
		car.spent += cost
	return {"hours": hours, "cost": cost}

## The kid from the bait shop works slower than you, and wants paying.
const HELPER_RATE := 14

static func helper_quote(g: Dictionary, car: Dictionary, tool: String, pct: float) -> Dictionary:
	var c := body_work({"tools": g.tools, "used": 0, "cash": 0}, {"model": car.model, "hours": 0, "spent": 0}, tool, pct)
	return {"hours": c.hours * 0.6, "cost": c.cost + c.hours * HELPER_RATE + 4}

static func buy_tool(g: Dictionary, id: String) -> Dictionary:
	var t: Dictionary = SimFaults.TOOLS[id]
	if g.tools.has(id):
		return _no("You own one.")
	if g.cash < t.cost:
		return _no("It costs %s." % SimHaggle.money(t.cost))
	spend(g, t.cost, t.name)
	g.tools.append(id)
	return {"ok": true}

static func upgrade_bay(g: Dictionary) -> Dictionary:
	if g.bay + 1 >= BAYS.size():
		return _no("There is no more building to rent.")
	var next: Dictionary = BAYS[int(g.bay) + 1]
	if g.cash < next.price:
		return _no("It costs %s." % SimHaggle.money(next.price))
	spend(g, next.price, "Took on " + next.name.to_lower())
	g.bay += 1
	return {"ok": true}

static func buy_lot(g: Dictionary) -> Dictionary:
	if g.ownsLot:
		return _no("It is already yours.")
	if g.cash < LOT_PRICE:
		return _no("The owner wants %s." % SimHaggle.money(LOT_PRICE))
	spend(g, LOT_PRICE, "Bought the building")
	g.ownsLot = true
	return {"ok": true}

# ---------- selling ----------

static func _hidden_drop(car: Dictionary) -> float:
	return SimCar.clean_value(car) * 0.36 * (1.0 - exp(-car.body.metrics.hidden * 11))

static func _disclosed(car: Dictionary) -> Array:
	var d: Variant = car.get("disclosed")
	return d if d != null else []

## Everything you know is wrong with it, which is everything you can choose to admit: [{id, label, drop, symptom?}].
static func admissible(car: Dictionary) -> Array:
	var out := []
	for f: String in car.known.proven:
		if not SimFaults.FAULTS[f].benign and SimCar.has_fault(car, f):
			out.append({"id": f, "label": SimFaults.FAULTS[f].name, "drop": SimCar.fault_drop(car, f)})
	var active := SimCar.active_symptoms(car)
	for s: Dictionary in SimCar.suspicions(car):
		if active.has(s.symptom):
			out.append({"id": s.symptom, "label": SimFaults.SYMPTOMS[s.symptom].short, "drop": SimCar.suspicion_drop(car, s.symptom) * 0.6, "symptom": true})
	if car.body.metrics.hidden > 0.012 and (car.known.magnet or car.body.get("covered")):
		out.append({"id": "hidden", "label": "Rust painted over", "drop": _hidden_drop(car)})
	return out

## Park it on the lot. `disclosed` is the ids from admissible() you own up to. Buyers come in the morning.
static func list_for_sale(g: Dictionary, car: Dictionary, price: float, disclosed := []) -> Dictionary:
	car.merge({"status": "sale", "price": SimMath.js_round(price), "disclosed": disclosed.duplicate(), "listedDay": g.day}, true)
	_forget_visits(g, car)
	return {"ok": true}

static func unlist(g: Dictionary, car: Dictionary) -> void:
	car.status = "bay"
	_forget_visits(g, car)

static func _forget_visits(g: Dictionary, car: Dictionary) -> void:
	g.visits = g.visits.filter(func(v: Dictionary) -> bool: return v.carId != car.id)

## Strangers price in the chance that you are lying. Admitting to faults, showing what you have put right, receipts and a good name all buy it back.
static func trust(g: Dictionary, car: Dictionary) -> float:
	return _trust(g, _open(car, _disclosed(car)), _papers(car))

## Somebody who can point at a flaw, or at a repair, has nothing to hide. In the browser game only a flaw counted, and the last repair
## you made took it away again: the car was worth less for being sound. Changed on purpose, see make_golden.mjs.
static func _open(car: Dictionary, told: Array) -> bool:
	return not told.is_empty() or not car.known.fitted.is_empty()

static func _papers(car: Dictionary) -> int:
	return car.receipts.filter(func(x: Dictionary) -> bool: return x.source != "scrap").size()

static func _trust(g: Dictionary, open: bool, papers: int) -> float:
	return minf(1.04, 0.7 + (g.rep / 100.0) * 0.3 + (0.06 if open else 0.0) + minf(0.06, papers * 0.02))

## What it should fetch from an ordinary buyer once everything is put right.
## It counts on one repair and its receipt to begin with, so the figure only ever goes up as you do the work.
static func resale(g: Dictionary, car: Dictionary) -> float:
	return SimCar.clean_value(car) * demand_for(g, car.model) * minf(1.02, maxf(trust(g, car), _trust(g, true, 0) + 0.02))

## What admitting to these things costs you in the asking price.
static func _told_drop(car: Dictionary, told: Array) -> float:
	var lost := 0.0
	for a: Dictionary in admissible(car):
		if told.has(a.id):
			lost += a.drop * 0.78
	return lost

## What it should fetch as it stands, admitting to the given list.
static func asking(g: Dictionary, car: Dictionary, told: Array) -> float:
	return maxf(60.0, (SimCar.appraise(car).value - _told_drop(car, told)) * (demand_for(g, car.model) * _trust(g, _open(car, told), _papers(car)) * 1.01))

static func scrap_quote(car: Dictionary) -> int:
	return SimMath.js_round(SimCar.scrap_value(car))

## Fresh paint over rust looks right from ten feet. Up close, a bit less so.
static func _cover_tell(car: Dictionary) -> float:
	return clampf(0.12 + car.body.metrics.hidden * 6.0, 0.0, 0.75)

## What one buyer would pay at most, and what their own checks turn up.
static func _buyer_view(g: Dictionary, r: SimRng, car: Dictionary, p: Dictionary) -> Dictionary:
	var disclosed := _disclosed(car)
	var looks: float = SimCar.appraise(car, {"demand": demand_for(g, car.model), "fuss": p.cosmetics}).value
	var liked := SimMath.overlap(p.likes, SimModels.MODELS[car.model].tags)
	var most := minf(p.cap, (looks - _told_drop(car, disclosed)) * p.pays * (1.06 if liked else 0.95) * r.between(0.92, 1.08) * trust(g, car))

	# A good name makes people look less hard.
	var skill := clampf(p.skill * (1.18 - g.rep / 230.0), 0.05, 1.0)
	var findings := []
	var active := SimCar.active_symptoms(car)
	for c: String in p.checks:
		for s: String in SimFaults.CHECKS[c].shows:
			if not active.has(s):
				continue
			var fault: String = car.signs.keys().filter(func(f: String) -> bool: return car.signs[f].has(s))[0]
			# They have heard what goes wrong with these, so they look twice at that.
			if not r.chance(1.0 - (1.0 - skill) * 0.6 if SimNotebook.is_weak(car.model, fault) else skill):
				continue
			if disclosed.has(fault) or disclosed.has(s) or findings.any(func(x: Dictionary) -> bool: return x.fault == fault):
				continue
			var benign: bool = SimFaults.FAULTS[fault].benign
			var drop := SimCar.suspicion_drop(car, s) * 0.4 if benign else SimCar.fault_drop(car, fault) * 0.85
			if drop > 10:
				findings.append({"id": s, "fault": fault, "label": SimFaults.SYMPTOMS[s].short, "drop": drop, "benign": benign, "spot": SimFaults.SYMPTOMS[s].spot})
	var tell := _cover_tell(car)
	if car.body.metrics.hidden > 0.012 and not disclosed.has("hidden") and r.chance(maxf(skill, tell) if p.get("magnet", false) else tell * (0.5 + skill)):
		findings.append({"id": "hidden", "fault": "hidden", "label": "Rust under the paint", "drop": _hidden_drop(car), "benign": false, "spot": "body"})
	return {"max": maxf(SimCar.scrap_value(car) * 0.9, most), "findings": SimMath.sorted_by(findings, func(x: Dictionary) -> float: return x.drop, true).slice(0, 3)}

## Who turns up in the morning for each car on the lot.
static func _roll_visits(g: Dictionary, r: SimRng, more := 0) -> void:
	g.visits = []
	for car: Dictionary in g.cars:
		if car.get("status") != "sale":
			continue
		var crowd := [maxf(0.3, 3.0 - g.rep / 18.0), 3.0, 0.4 + g.rep / 22.0, g.rep / 45.0]
		var tries: int = r.weighted([0, 1, 2, 3], func(n: int) -> float: return crowd[n])
		var tags: Array = SimModels.MODELS[car.model].tags
		var floor_price: float = car.price * 0.8
		for i in mini(3, tries + more):
			var p: Dictionary = r.weighted(SimPeople.BUYERS.values(), func(b: Dictionary) -> float:
				return 0.0 if b.cap < floor_price else b.odds * (2.6 if SimMath.overlap(b.likes, tags) else 1.0 if b.id == "flipper" else 0.6))
			# One of the flippers who turns up is Rico, unless Rico has stopped speaking to you.
			if p.id == "flipper" and SimRival.trading(g) and SimRival.mood(g) != "feud" and g.rival.lot.size() < 4 and g.rival.cash > floor_price and r.chance(0.5):
				p = SimPeople.BUYERS.rico
			var view := _buyer_view(g, r, car, p)
			if p.id == "rico":
				view.max = minf(view.max, g.rival.cash)
			# Nobody drives over for a car priced far above what it looks worth to them.
			if view.max < floor_price:
				continue
			var shop: Variant = null if p.id == "rico" else SimRival.rival_finding(g, r, car, view.max)
			if shop:
				view.findings = ([shop] + view.findings).slice(0, 3)
			g.visits.append({"id": _uid(g, "v"), "carId": car.id, "buyer": p.id, "name": r.pick(p.names), "price": car.price, "max": view.max, "findings": view.findings})

## Meet somebody who came about a car. Returns {ok, visit, car}.
static func start_buyer(g: Dictionary, id: String) -> Dictionary:
	var v: Variant = SimMath.by_id(g.visits, id)
	if v == null:
		return _no("They left.")
	if hours_left(g) < BUYER_HOURS:
		return _no("Too late in the day. They will not wait in the dark.")
	g.used += BUYER_HOURS
	# If the car they were comparing yours with has gone, so has the argument.
	v.findings = v.findings.filter(func(f: Dictionary) -> bool: return f.get("rival") == null or SimMath.by_id(g.rival.lot, f.rival) != null)
	g.visits = SimMath.without(g.visits, v)
	return {"ok": true, "visit": v, "car": SimMath.by_id(g.cars, v.carId)}

static func _drop_car(g: Dictionary, car: Dictionary) -> void:
	g.cars = SimMath.without(g.cars, car)
	_forget_visits(g, car)

## Hand it over. `h` is the talk that led here, or {who, lies, discussed, deposit?}. Returns {profit, secrets}.
## Anything you kept quiet can come back in 3 to 8 days.
## h.loose: faults that your own work on it will turn into, see Assembly.come_undone().
static func sell(g: Dictionary, car: Dictionary, price: int, h := {}) -> Dictionary:
	earn(g, price - h.get("deposit", 0), "Sold " + SimModels.full_name(car))
	var profit: float = price - car.paid - car.spent
	g.stats.sold += 1
	g.stats.profit += profit
	SimNotebook.sold(g, car, profit)
	if not g.stats.best or profit > g.stats.best.profit:
		g.stats.best = {"profit": SimMath.js_round(profit), "name": SimModels.label(car)}
	_drop_car(g, car)
	var told := _disclosed(car)
	var lies: Array = h.get("lies", [])
	var discussed: Array = h.get("discussed", [])
	var known: Array = admissible(car).map(func(a: Dictionary) -> String: return a.id)
	var secrets := 0
	var angry := []
	var r := SimRng.of(g)
	# Nobody drives back over torn seats they sat on.
	var issues: Array = SimCar.real_faults(car).filter(func(f: String) -> bool: return f != "seats" and (f != "clocked" or known.has(f)))
	if car.body.metrics.hidden > 0.015:
		issues.append("hidden")
	for f: String in issues:
		var hidden := f == "hidden"
		var shown: Array = ["hidden"] if hidden else [f] + car.signs[f]
		if SimMath.overlap(shown, told) or (discussed.has(f) and not lies.has(f)):
			continue
		var knew := SimMath.overlap(shown, known) or lies.has(f)
		if knew:
			secrets += 1
		if r.chance(0.85 if lies.has(f) else 0.6 if knew else 0.42):
			var drop := SimCar.clean_value(car) * 0.2 if hidden else SimCar.fault_drop(car, f)
			angry.append({
				"day": g.day + r.whole(3, 8), "name": h.get("who", "The buyer"), "car": SimModels.label(car), "fault": f,
				"label": "Rust bubbling through the paint" if hidden else SimFaults.FAULTS[f].name, "knew": knew, "refund": SimCar.round_money(minf(price * 0.7, drop * 0.9)),
			})
	# Your own work that was not done up: it holds on the way home. They were not told, and the marks of your wrench are on it.
	for f: String in h.get("loose", []):
		if not car.signs.has(f) and SimFaults.FAULTS.has(f) and not SimFaults.FAULTS[f].benign and r.chance(0.8):
			angry.append({"day": g.day + r.whole(3, 8), "name": h.get("who", "The buyer"), "car": SimModels.label(car), "fault": f,
				"label": "%s, from your own repair" % SimFaults.FAULTS[f].name, "knew": true, "refund": SimCar.round_money(minf(price * 0.7, SimCar.fault_drop(car, f) * 0.9))})
	r.keep(g)
	# Rico does not ask for refunds. Rico puts it on the lot and thinks about you.
	if h.get("who") == SimRival.RIVAL:
		with_rng(g, func(q: SimRng) -> Dictionary: return SimRival.take_in(g, q, car, price, true))
		SimRival.anger(g, 22 if secrets else -12)
		angry.clear()
	# One visit per buyer, about the worst of it. Finding several things makes them want more of their money back.
	if angry:
		var sum := 0.0
		for a: Dictionary in angry:
			sum += a.refund
		var worst: Dictionary = SimMath.sorted_by(angry, func(a: Dictionary) -> float: return a.refund, true)[0]
		worst.id = _uid(g, "k")
		worst.knew = angry.any(func(a: Dictionary) -> bool: return a.knew)
		worst.refund = SimCar.round_money(minf(price * 0.8, sum * 0.85))
		g.comebacks.append(worst)
	if secrets:
		g.stats.lies += secrets
		_rep(g, -1.5 * secrets)
	else:
		g.stats.honest += 1
		_rep(g, 4.0 if told else 2.5)
	return {"profit": profit, "secrets": secrets}

static func _rep(g: Dictionary, change: float) -> void:
	g.rep = clampf(g.rep + change, 0.0, 100.0)

static func scrap_car(g: Dictionary, car: Dictionary) -> int:
	var v := scrap_quote(car)
	earn(g, v, "Scrapped " + SimModels.full_name(car))
	g.stats.profit += v - car.paid - car.spent
	_drop_car(g, car)
	return v

# ---------- car orders ----------

static func take_order(g: Dictionary, id: String) -> Dictionary:
	var o: Variant = SimMath.by_id(g.orders, id)
	if o == null or o.taken:
		return _no("That one is settled.")
	if SimOrders.taken(g).size() >= SimOrders.TAKE_MAX:
		return _no("You have two orders already. Finish one first.")
	o.taken = true
	o.due = g.day + o.days
	earn(g, o.deposit, "Deposit from " + o.name)
	return {"ok": true, "order": o}

## One go at a better price. A good name helps. Some people just hang up. Returns {ok, result: more|same|gone, order}.
static func ask_more(g: Dictionary, id: String) -> Dictionary:
	var o: Variant = SimMath.by_id(g.orders, id)
	if o == null or o.taken or o.asked:
		return _no("You have asked already.")
	o.asked = true
	var r := SimRng.of(g)
	var result := "same"
	if r.chance(clampf(0.25 + g.rep / 250.0, 0.0, 0.6)):
		o.pay = SimCar.round_money(o.pay * 1.1)
		o.deposit = SimCar.round_money(o.pay * 0.1)
		result = "more"
	elif r.chance(0.35):
		g.orders = SimMath.without(g.orders, o)
		g.orderNext = maxi(g.orderNext, g.day + 2)
		result = "gone"
	r.keep(g)
	return {"ok": true, "result": result, "order": o}

static func _end_order(g: Dictionary, o: Dictionary, cost: float) -> void:
	g.orders = SimMath.without(g.orders, o)
	if o.taken:
		spend(g, o.deposit, "Gave %s the deposit back" % o.name)
		_rep(g, -cost)
	g.orderNext = maxi(g.orderNext, g.day + SimOrders.QUIET)

## Tell them you cannot do it. The deposit goes back.
static func drop_order(g: Dictionary, id: String) -> void:
	var o: Variant = SimMath.by_id(g.orders, id)
	if o:
		_end_order(g, o, 3)

## They go over the car, check what they asked for, and pay what was agreed: {ok, done, profit, secrets}.
## Or they do not: {ok, refused: [{id, fault, label}], lied, hinted, over}. `over` means they are gone for good.
static func deliver(g: Dictionary, o: Dictionary, car: Dictionary, loose := []) -> Dictionary:
	if not o.taken or not SimMath.by_id(g.orders, o.id):
		return _no("That order is closed.")
	if not SimOrders.fits(o, car):
		return _no("That is not the car they asked for.")
	if hours_left(g) < SimOrders.ORDER_HOURS:
		return _no("Too late in the day. Try them in the morning.")
	g.used += SimOrders.ORDER_HOURS
	var own: Array = admissible(car).map(func(a: Dictionary) -> String: return a.id)
	var knew := func(x: Dictionary) -> bool: return own.has(x.fault) or SimMath.overlap(car.signs.get(x.fault, []), own)
	var look: Dictionary = with_rng(g, func(r: SimRng) -> Dictionary: return SimOrders.inspect(o, car, r))
	if look.found:
		# Knowing is worse than suspecting, and suspecting is worse than not having looked.
		o.tries += 1
		var lied: bool = look.found.any(func(x: Dictionary) -> bool: return own.has(x.fault))
		var hinted: bool = not lied and look.found.any(knew)
		var over := SimOrders.last_try(o)
		_rep(g, -5 if lied else -3 if hinted else -2)
		if over:
			_end_order(g, o, 3)
		return {"ok": true, "refused": look.found, "lied": lied, "hinted": hinted, "over": over}
	g.orders = SimMath.without(g.orders, o)
	g.orderNext = maxi(g.orderNext, g.day + SimOrders.QUIET)
	car.disclosed = SimOrders.off_list(o, car)
	g.stats.orders = g.stats.get("orders", 0) + 1
	var out := {"ok": true, "done": true}
	out.merge(sell(g, car, o.pay, {"who": o.name, "deposit": o.deposit, "lies": look.missed.filter(knew).map(func(x: Dictionary) -> String: return x.fault), "discussed": [], "loose": loose}))
	return out

## Somebody was counting on that car. If Rico is open for business, they cross the road.
static func _orders_overnight(g: Dictionary, r: SimRng) -> Dictionary:
	var rep := SimOrders.night(g, r)
	var missed := []
	for o: Dictionary in rep.missed:
		_end_order(g, o, 7)
		var rico := SimRival.trading(g)
		if rico:
			g.rival.cash += o.pay * 0.25
		missed.append({"name": o.name, "model": o.model, "deposit": o.deposit, "rico": rico})
	rep.missed = missed
	return rep

# ---------- people who come back ----------

## What it costs to put a car right before they come to you. They ask for less as long as they are not yet angry.
static func early_price(c: Dictionary) -> int:
	return SimCar.round_money(c.refund * 0.7)

## You ring somebody who is about to come back, and pay. {cost}, or {short: what it costs} when you do not have it.
static func make_it_right(g: Dictionary, id: String) -> Dictionary:
	var c: Variant = SimMath.by_id(g.comebacks, id)
	if c == null:
		return {}
	var cost := early_price(c)
	if g.cash < cost:
		return {"short": cost}
	g.comebacks = SimMath.without(g.comebacks, c)
	spend(g, cost, "Put right for " + c.name)
	g.stats.profit -= cost
	_rep(g, 1.0 if c.knew else 3.0)
	return {"cost": cost}

## Somebody in g.mail wants their money. Pay the refund, or say it was sold as seen. {court: award} when they sued and won.
static func answer_comeback(g: Dictionary, id: String, pay: bool) -> Dictionary:
	var c: Variant = SimMath.by_id(g.mail, id)
	if c == null:
		return {}
	g.mail = SimMath.without(g.mail, c)
	if pay:
		spend(g, c.refund, "Refunded " + c.name)
		g.stats.profit -= c.refund
		_rep(g, -4.0 if c.knew else 1.5)
		return {}
	_rep(g, -12 if c.knew else -6)
	# Refuse someone you lied to and some of them go to small claims court.
	if c.knew and with_rng(g, func(r: SimRng) -> bool: return r.chance(0.25 + (100.0 - g.rep) / 160.0)):
		var award := SimCar.round_money(c.refund * 1.35)
		spend(g, award, "Court awarded " + c.name)
		g.stats.profit -= award
		return {"court": award}
	return {}

# ---------- the clock ----------

## Close up for the night. `bubble`, if given, is func(car, r) -> metrics or null: the surface of the car pushes hidden rust back
## through the paint and measures itself again. Without it the rules do the sum on the numbers alone.
## Returns the morning report: {day, rent, bubbled: [car id], seized: name|null, over, rival: SimRival.night(), orders: {missed, fresh, soon}}.
## more: how many people come by for each car on top of the usual, when the sales row is lit.
static func end_day(g: Dictionary, bubble := Callable(), more := 0) -> Dictionary:
	var report := {"day": g.day, "rent": 0, "bubbled": [], "seized": null, "over": false, "rival": null, "orders": null}
	g.day += 1
	g.used = clampf(g.used - DAY_HOURS, 0.0, DAY_HOURS * 2.0) # overtime on a big job carries over
	if not g.ownsLot and (int(g.day) - 1) % RENT_EVERY == 0:
		var rent: int = bay_info(g).rent
		spend(g, rent, "Rent")
		report.rent = rent
		if g.cash < 0:
			if g.cars:
				var victim: Dictionary = SimMath.sorted_by(g.cars, func(c: Dictionary) -> float: return SimCar.true_worth(c).value)[0]
				g.cars = SimMath.without(g.cars, victim)
				earn(g, SimMath.js_round(SimCar.true_worth(victim).value * 0.5), "Landlord took the " + SimModels.MODELS[victim.model].name)
				report.seized = SimModels.label(victim)
			if g.cash < 0 and not g.cars:
				g.over = "broke"
				report.over = true
				return report
	var r := SimRng.of(g)
	if (int(g.day) - 1) % 4 == 0:
		g.news = r.pick(NEWS.filter(func(n: Dictionary) -> bool: return n.text != g.news.text)).duplicate(true)
	report.rival = SimRival.night(g, r)
	report.orders = _orders_overnight(g, r)
	_refresh_listings(g, r, 5 + (1 if g.rep > 65 else 0) + (1 if g.bay > 1 else 0))
	_scout(g, r)
	SimRival.eyes(g, r, report.rival)
	g.auction = null
	if g.day >= AUCTION_FIRST and (int(g.day) + 1) % AUCTION_EVERY == 0:
		g.auction = _roll_auction(g, r)
	for car: Dictionary in g.cars:
		var before: float = car.body.metrics.rust
		if bubble.is_valid():
			var m: Variant = bubble.call(car, r)
			if m:
				car.body.metrics = m
		else:
			_bubble_numbers(g, car)
		if car.body.metrics.rust - before > 0.004:
			report.bubbled.append(car.id)
	_roll_visits(g, r, more)
	r.keep(g)
	g.mail.append_array(g.comebacks.filter(func(x: Dictionary) -> bool: return x.day <= g.day))
	g.comebacks = g.comebacks.filter(func(x: Dictionary) -> bool: return x.day > g.day)
	if g.rep < 40:
		_rep(g, 0.4)
	return report

## A quarter of the rust you painted over comes back every night from the third one on.
static func _bubble_numbers(g: Dictionary, car: Dictionary) -> void:
	var m: Dictionary = car.body.metrics
	var covered: Variant = car.body.get("covered")
	if m.hidden > 0.004 and covered and g.day - covered >= 3:
		var back: float = m.hidden * 0.25
		m.hidden -= back
		m.rust += back
