class_name Goals
extends RefCounted
## Something to aim for once the first car is sold. They come in an order that shows you the town, three at a time, and each brings a little money.
## What the rules count is read from them. Game.extra.goals: {done: [id], auction, rico (times), from the first sale on}

const ALL: Array[Dictionary] = [
	{"id": "three", "text": "Sell 3 cars", "of": 3, "pays": 150, "how": "The paper with the cars is on the computer in the office."},
	{"id": "tool", "text": "Buy a tool from the catalog", "of": 1, "pays": 100, "how": "The hint key tells you when one pays for itself. The catalog is in the office."},
	{"id": "thousand", "text": "Earn $1,000 with one car", "of": 1000, "pays": 200, "money": true, "how": "Buy it cheap, mend what you find, then wash and paint it."},
	{"id": "honest", "text": "Sell 3 cars with nothing to hide", "of": 3, "pays": 150, "how": "Mend what you know of, or tell the buyer."},
	{"id": "order", "text": "Bring somebody the car they ordered", "of": 1, "pays": 250, "how": "The phone in the office rings when somebody is looking for one."},
	{"id": "bay", "text": "Rent a second bay", "of": 1, "pays": 300, "how": "Then you can work on two cars. It is in the catalog in the office."},
	{"id": "auction", "text": "Win a car at the auction", "of": 1, "pays": 250, "how": "There is one every few days. The computer in the office takes you there."},
	{"id": "kinds", "text": "Sell 5 different models", "of": 5, "pays": 400, "how": "Every kind of car has faults of its own. Your notebook keeps them."},
	{"id": "rico", "text": "Buy a car before Rico gets it", "of": 1, "pays": 300, "how": "The one Rico wants is marked in the paper, and gone the next day."},
	{"id": "ten", "text": "Sell 10 cars", "of": 10, "pays": 500, "how": "One after the other."},
	{"id": "classic", "text": "Sell a classic", "of": 1, "pays": 500, "how": "An old car from the sixties or seventies. They cost more and bring more."},
	{"id": "five", "text": "Earn $5,000 with one car", "of": 5000, "pays": 750, "money": true, "how": "For that you need a car that is worth a lot when it is right."},
	{"id": "four", "text": "Have four bays and the lit sales row", "of": 3, "pays": 1500, "quiet": true, "how": "One more bay after the other, from the catalog in the office."},
	{"id": "all", "text": "Sell one of every model", "of": 13, "pays": 5000, "how": "There are 13."},
	{"id": "house", "text": "Buy the whole building", "of": 1, "pays": 0, "how": "Then nobody comes for the rent any more."},
]

static func on() -> bool:
	return Game.active() and not Game.free and Game.practice == "" and Game.g.stats.sold > 0 and not (Game.extra.get("tutorial", {}) as Dictionary).get("on", false)

## How far you are.
static func have(id: String) -> int:
	var g := Game.g
	match id:
		"three", "ten": return g.stats.sold
		"thousand", "five": return maxi(0, int(g.stats.best.profit)) if g.stats.best else 0
		"honest": return g.stats.honest
		"tool": return (g.tools as Array).size() - 1 + Toolkit.BUY.keys().filter(Toolkit.has).size() # the magnet was there from the start
		"order": return g.stats.get("orders", 0)
		"bay", "four": return int(g.bay)
		"kinds", "all": return sold_models().size()
		"classic": return sold_models().filter(func(m: String) -> bool: return SimModels.MODELS[m].tags.has("classic")).size()
		"house": return 1 if g.ownsLot else 0
	return _book().get(id, 0)

static func sold_models() -> Array:
	return Game.g.notes.keys().filter(func(m: String) -> bool: return SimModels.MODELS.has(m) and Game.g.notes[m].get("sold", 0) > 0)

static func _book() -> Dictionary:
	if not Game.extra.has("goals"):
		Game.extra.goals = {"done": []}
		if Game.active() and Game.g.stats.sold > 1: # a career from before there were goals: what you did long ago is done, and not paid
			Game.extra.goals.done = ALL.filter(func(x: Dictionary) -> bool: return have(x.id) >= x.of).map(func(x: Dictionary) -> String: return x.id)
	return Game.extra.goals

## Something the rules do not count: "auction" or "rico".
static func count(id: String) -> void:
	_book()[id] = _book().get(id, 0) + 1

static func done(id: String) -> bool:
	return _book().done.has(id)

## What you have just reached. It is paid at once. [{id, text, pays ...}]
static func reached() -> Array:
	if not on():
		return []
	var b := _book()
	var out: Array = ALL.filter(func(x: Dictionary) -> bool: return not b.done.has(x.id) and have(x.id) >= x.of)
	for x: Dictionary in out:
		b.done.append(x.id)
		if x.pays > 0:
			SimGame.earn(Game.g, x.pays, "Goal reached")
	return out

static func _far(x: Dictionary) -> String:
	var n := have(x.id)
	if x.get("quiet", false) or x.of == 1:
		return ""
	return "Your best so far: %s" % Facts.money(n) if x.get("money", false) else "%d of %d" % [n, x.of]

## The next three, for the list under your money.
static func next() -> Array:
	if not on():
		return []
	var out: Array = []
	for x: Dictionary in ALL:
		if not done(x.id) and out.size() < 3:
			var far := _far(x)
			out.append({"text": x.text + (" (%s)" % far if far and not x.get("money", false) else ""), "now": out.is_empty(), "how": x.how if out.is_empty() else ""})
	return out

## The page with all of them.
static func page() -> Dictionary:
	var shown := next().size()
	var rows: Array = []
	for x: Dictionary in ALL:
		var is_done := done(x.id)
		var now: bool = not is_done and shown > 0
		if now:
			shown -= 1
		rows.append({"text": x.text, "how": x.how, "done": is_done, "now": now, "far": "" if is_done else _far(x), "pays": x.pays})
	return {"rows": rows, "started": on()}
