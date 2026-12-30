class_name SimSave
extends RefCounted
## Between a saved garage and the rules: mends old saves, checks a save from the browser game, and turns text into numbers the rules can use.
##
## Every `g` that comes from a file has to go through one of these before anything else touches it:
##   SimSave.open(g)               a career this game wrote itself
##   SimSave.from_browser(text)    what the player copied out of the browser

## Written in body.map in place of the browser's own paint map, which only fits the browser's car models.
## It has to be something: the rules read it as "this car has been measured, do not guess its numbers again".
const FROM_BROWSER := "browser"

# What a save has to hold for the rules to run. A "?" after a name: it may be missing. After a kind: it may be null.
# Kinds: number, text, yes (true or false), object, or a table to look the name up in. [kind] is a list of them.
const _DENT := {"seed": "number", "size": "number", "out": "number"}
const _METRICS := {"rust": "number", "hidden": "number", "bare": "number", "primer": "number", "fresh": "number", "dirt": "number", "patchy?": "number"}
const _BODY := {
	"rustLevel": "number", "cover": "number", "dirt": "number", "mismatch": "text?", "mismatchHex?": "text?", "dents": [_DENT], "metrics": _METRICS,
	"map?": "text?", "paint?": "text?", "covered?": "number?", "booth?": "yes", "oddCount?": "number",
}
const _KNOWN := {"seen": ["symptom"], "checks": ["check"], "proven": ["fault"], "cleared": ["fault"], "fitted": "object", "magnet": "yes", "miles?": "yes"}
const _CAR := {
	"id": "text", "model": "model", "year": "number", "seed": "number", "color": "text", "miles": "number", "trueMiles": "number", "signs": "signs", "body": _BODY, "known": _KNOWN,
	"receipts": [{"id": "fault", "part": "text", "source": "source", "bonus": "number"}], "paid": "number", "spent": "number", "hours": "number",
	"status?": "text", "slot?": "number?", "price?": "number?", "disclosed?": ["text"], "listedDay?": "number", "boughtDay?": "number", "sellerName?": "text",
}
const _LISTING := {
	"id": "text", "car": _CAR, "seller": "seller", "sellerName": "text", "ask": "number", "reserve": "number", "knows": ["fault"], "ad": ["text"], "minutes": "number", "left": "number?",
	"days": "number", "place": "text", "seen": "yes", "dead": "yes",
}
const _FINDING := {"id": "text", "fault": "text", "label": "text", "drop": "number", "rival?": "text", "benign?": "yes"}
const _VISIT := {"id": "text", "carId": "text", "buyer": "buyer", "name": "text", "price": "number", "max": "number", "findings": [_FINDING]}
const _GRUDGE := {"id": "text", "day": "number", "name": "text", "car": "text", "fault": "text", "label": "text", "knew": "yes", "refund": "number"}
const _LOT := {"id": "text", "car": _CAR, "limits": "limits", "demand": "number", "start": "number", "dear": "yes", "done": "text?", "price": "number?"}
const _ORDER := {
	"id": "text", "client": "client", "name": "text", "model": "model", "miles": "number?", "needs": ["area"], "pay": "number", "deposit": "number", "until": "number", "days": "number",
	"due": "number?", "taken": "yes", "asked": "yes", "tries": "number",
}
const _GAME := {
	"v": "number", "seed": "number", "rng": "number", "nextId": "number", "day": "number", "used": "number", "cash": "number", "rep": "number", "tools": ["tool"], "bay": "number",
	"cars": [_CAR], "listings": [_LISTING], "auction?": "object?", "rival": {"heat": "number", "cash": "number", "eye": "text?", "lot": [_LISTING], "ends": "number?", "shut": "number?"},
	"orders": [_ORDER], "orderNext": "number", "notes": "notes", "visits": [_VISIT], "comebacks": [_GRUDGE], "mail": [_GRUDGE], "news": {"text": "text", "tags": "object"},
	"stats": {"bought": "number", "sold": "number", "profit": "number", "best": "object?", "lies": "number", "honest": "number"}, "ledger": [{"day": "number", "amount": "number", "why": "text"}],
	"ownsLot": "yes", "over": "text?", "tips": "object",
}
const _AUCTION := {"day": "number", "crowd": ["bidder"], "lots": [_LOT], "left": "number", "entered": "yes", "at": "number"}

## A career from disk, ready for the rules. JSON only has one kind of number, so whole ones are made whole again.
static func open(g: Dictionary) -> Dictionary:
	return upgrade(tidy(g))

## The other way. Never sort the keys: the rules roll dice over some lists in the order they were written down.
static func to_text(g: Dictionary) -> String:
	return JSON.stringify(g, "", false, true)

## Saves from before a feature existed get it from here on. Changes `g` and returns it.
static func upgrade(g: Dictionary) -> Dictionary:
	for x: Array in [["notes", {}], ["orders", []], ["orderNext", 0], ["rival", SimRival.new_rival()]]:
		if g.get(x[0]) == null:
			g[x[0]] = x[1]
	# Old saves may have Rico after a car before Rico is due: let that one go.
	if not SimRival.arrived(g):
		g.rival.eye = null
	return g

## The same thing with 3.0 written as 3, all the way down.
static func tidy(v: Variant) -> Variant:
	if v is float:
		return int(v) if v == floorf(v) and absf(v) < 9007199254740992.0 else v
	if v is Array:
		return v.map(tidy)
	if v is Dictionary:
		var out := {}
		for k: Variant in v:
			out[k] = tidy(v[k])
		return out
	return v

## Read the text a player copied out of the browser. {ok: true, g} or {ok: false, why}, with `why` a sentence to show them.
static func from_browser(text: String) -> Dictionary:
	text = text.strip_edges().trim_prefix("\ufeff")
	# Copied from the console by hand it still has its quotes on.
	if text.length() > 1 and text[0] == "'" and text[-1] == "'":
		text = text.substr(1, text.length() - 2)
	if text in ["", "null", "undefined"]:
		return _no("There is nothing there. Open the browser game first, on the same computer and in the same browser you played it in.")
	var j := JSON.new()
	if j.parse(text) != OK:
		return _no("That is not a whole save. Part of it may be missing, so copy it again.")
	var g: Variant = j.data
	if g is String:
		if j.parse(g) != OK:
			return _no("That is not a whole save. Part of it may be missing, so copy it again.")
		g = j.data
	if not g is Dictionary or not g.has("v") or not g.has("cars"):
		return _no("That is not a save from Rust to Riches.")
	if not g.v is float or g.v != 1.0:
		return _no("That save is from a version this game does not know.")
	g = tidy(g)
	for k: String in ["rival", "listings"]:
		if g.get(k) != null and not (g[k] is Dictionary if k == "rival" else g[k] is Array):
			return _no("That save is damaged: %s is not what it should be." % k)
	var wrong := _wrong({"rival?": _GAME.rival, "stats": _GAME.stats, "day": "number"}, g, "")
	if not wrong:
		upgrade(g)
		wrong = check(g)
	if wrong:
		return _no("That save is damaged: %s is not what it should be." % wrong)
	if g.over:
		return _no("That garage is closed. The landlord changed the locks.")
	for car: Dictionary in g.cars + g.listings.map(_car_of) + g.rival.lot.map(_car_of):
		if car.body.get("map"):
			car.body.map = FROM_BROWSER
	return {"ok": true, "g": g}

static func _no(why: String) -> Dictionary:
	return {"ok": false, "why": why}

static func _car_of(l: Dictionary) -> Dictionary:
	return l.car

## Where a save is not what the rules expect, such as "cars 2, body, metrics", or "" when all is well.
static func check(g: Dictionary) -> String:
	var wrong := _wrong(_GAME, g, "")
	if wrong:
		return wrong
	if g.get("auction") and _wrong(_AUCTION, g.auction, "auction"):
		return _wrong(_AUCTION, g.auction, "auction")
	if g.bay < 0 or g.bay >= SimGame.BAYS.size() or not g.bay is int:
		return "bay"
	if g.day < 1 or not g.day is int:
		return "day"
	if not g.rng is int or g.rng < 0 or g.rng > SimRng.BITS:
		return "rng"
	return "nextId" if not g.nextId is int else ""

static func _wrong(want: Variant, v: Variant, at: String) -> String:
	if want is Dictionary:
		if not v is Dictionary:
			return at
		for k: String in want:
			var name := k.trim_suffix("?")
			var here := name if not at else at + ", " + name
			if not v.has(name):
				if k == name:
					return here
				continue
			var bad := _wrong(want[k], v[name], here)
			if bad:
				return bad
		return ""
	if want is Array:
		if not v is Array:
			return at
		for i in v.size():
			var bad := _wrong(want[0], v[i], "%s %d" % [at, i + 1])
			if bad:
				return bad
		return ""
	var kind: String = want
	if kind.ends_with("?"):
		if v == null:
			return ""
		kind = kind.trim_suffix("?")
	return "" if _is(kind, v) else at

static func _is(kind: String, v: Variant) -> bool:
	match kind:
		"number":
			return (v is int or v is float) and is_finite(v)
		"text":
			return v is String
		"yes":
			return v is bool
		"object":
			return v is Dictionary
		"signs": # fault: [symptoms]
			return v is Dictionary and v.keys().all(func(f: Variant) -> bool: return _is("fault", f) and v[f] is Array and v[f].all(func(s: Variant) -> bool: return _is("symptom", s)))
		"notes": # model: {habits: [faults], ...}
			return v is Dictionary and v.keys().all(func(m: Variant) -> bool: return _is("model", m) and v[m] is Dictionary and v[m].get("habits") is Array and v[m].habits.all(func(f: Variant) -> bool: return _is("fault", f)))
		"limits": # bidder: money
			return v is Dictionary and v.keys().all(func(b: Variant) -> bool: return _is("bidder", b) and _is("number", v[b]))
	var tables := {
		"fault": SimFaults.FAULTS, "symptom": SimFaults.SYMPTOMS, "check": SimFaults.CHECKS, "tool": SimFaults.TOOLS, "model": SimModels.MODELS, "seller": SimPeople.SELLERS, "buyer": SimPeople.BUYERS,
		"bidder": SimAuction.BIDDERS, "client": SimOrders.CLIENTS, "area": SimOrders.AREAS, "source": SimGame.SOURCES,
	}
	return (v is String or v is StringName) and tables[kind].has(v)
