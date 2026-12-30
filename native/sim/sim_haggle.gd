class_name SimHaggle
extends RefCounted
## One negotiation engine for both directions.
##
## `theirs` is the number they are currently saying. `limit` is the secret number they will not cross.
## Buying: theirs falls toward limit. Selling: theirs climbs toward limit.
## A talk `h` is a Dictionary: {role, person, who, theirs, limit, start, temper, maxTemper, stubborn, offers, played, pushed,
## silences, walked, over, price, line, ...}. `over` is null, "deal" or "dead". `line` is what they just said, or null.
## `p` is the person from SimPeople.SELLERS or SimPeople.BUYERS.

const TOLD := ["Nobody over there mentioned that.", "Rico said it was perfect. Twice.", "I nearly put money down on it. Thank you."]
const PAPERS := ["Fair. There was no paperwork over there.", "All right, yours has been looked after."]
const CALLED := ["Not on this one. Did you look?", "You read that somewhere. This one is fine.", "They all say that about these. Show me."]

static func money(v: float) -> String:
	return "$" + SimMath.commas(SimMath.js_round(v))

static func _base(role: String, p: Dictionary, who: String, theirs: float, limit: float) -> Dictionary:
	return {
		"role": role, "person": p.id, "who": who, "theirs": SimCar.round_money(theirs), "limit": limit, "start": SimCar.round_money(theirs),
		"temper": p.temper, "maxTemper": p.temper, "stubborn": p.stubborn,
		"offers": [], "played": [], "pushed": false, "silences": 0, "walked": false, "over": null, "price": null,
	}

static func _say(h: Dictionary, r: SimRng, p: Dictionary, key: String, word := "", with := "") -> void:
	var line: String = r.pick(p.get(key, ["..."]))
	h.line = line.replace("{%s}" % word, with) if word else line

# ---------- buying ----------

## The stickers you can play when buying, biggest first: [{id, kind: proven|suspect, label, drop, causes?, body?}].
static func evidence_cards(car: Dictionary) -> Array:
	var k: Dictionary = car.known
	var cards := []
	for f: String in k.proven:
		if not SimFaults.FAULTS[f].benign:
			cards.append({"id": f, "kind": "proven", "label": SimFaults.FAULTS[f].name, "drop": SimCar.fault_drop(car, f)})
	for s: Dictionary in SimCar.suspicions(car):
		cards.append({"id": s.symptom, "kind": "suspect", "label": SimFaults.SYMPTOMS[s.symptom].short, "drop": SimCar.suspicion_drop(car, s.symptom) * 0.5, "causes": s.causes})
	for l: Dictionary in SimCar.body_lines(car, k.magnet):
		if l.id == "dirt" or (l.id == "mismatch" and not k.checks.has("panels")):
			continue
		cards.append({"id": l.id, "kind": "proven", "label": l.label, "drop": -l.amount, "body": true})
	return SimMath.sorted_by(cards.filter(func(c: Dictionary) -> bool: return c.drop >= 8), func(c: Dictionary) -> float: return c.drop, true)

static func open_buy(r: SimRng, p: Dictionary, listing: Dictionary, car: Dictionary) -> Dictionary:
	var h := _base("buy", p, listing.sellerName, listing.ask, listing.reserve)
	h.knows = listing.knows
	h.low = minf(listing.reserve, maxf(SimCar.scrap_value(car) * 0.9, listing.reserve * 0.52))
	_say(h, r, p, "hello")
	return h

## Returns {effect: none|confess|shrug|cut, ...}. On a confession `reveal` is the fault they admit to: it is now proven.
static func play_card(h: Dictionary, r: SimRng, p: Dictionary, card: Dictionary, car: Dictionary) -> Dictionary:
	if h.over or h.played.has(card.id) or (card.kind == "habit" and h.get("bluffed", false)):
		return {"effect": "none"}
	h.played.append(card.id)
	if card.kind == "habit":
		return _bluff(h, r, p, card, car)
	var truth: Variant = card.id
	if card.kind == "suspect":
		truth = null
		for c: String in SimFaults.SYMPTOMS[card.id].causes:
			if SimCar.has_fault(car, c) and car.signs[c].has(card.id):
				truth = c
				break
	var knew: bool = h.knows.has(truth)
	if card.kind == "suspect":
		if knew and r.chance(p.honest):
			_shift(h, SimCar.fault_drop(car, truth) * 0.42)
			h.line = _confession(SimFaults.FAULTS[truth])
			return {"effect": "confess", "reveal": truth}
		# An unproven claim can simply be waved away.
		if r.chance(h.stubborn):
			if h.temper > 1:
				h.temper -= 1
			_say(h, r, p, "shrug")
			return {"effect": "shrug"}
		_shift(h, card.drop * 0.85)
		_say(h, r, p, "cave")
		return {"effect": "cut"}
	# Body damage is visible to both of you, so most of it is already in the price.
	var priced := 0.2 if card.get("body", false) and card.id != "hidden" else 0.35 if knew else 0.8
	_shift(h, card.drop * priced * (1.08 - h.stubborn * 0.3))
	_say(h, r, p, "cave")
	return {"effect": "cut", "knew": knew}

## The browser game said "undefined" here when the honest answer was a harmless one. Fixed.
static func _confession(f: Dictionary) -> String:
	if f.benign:
		return "I know what that is. %s. That is all it is." % f.name
	var part: Variant = f.get("part")
	return "You got me. %s It is the %s." % [f.ad, part.to_lower() if part else "mileage"]

## "They all go there." You have not looked, and they may well say so.
static func _bluff(h: Dictionary, r: SimRng, p: Dictionary, card: Dictionary, car: Dictionary) -> Dictionary:
	h.bluffed = true
	var f: Dictionary = SimFaults.FAULTS[card.fault]
	var has := SimCar.has_fault(car, card.fault)
	if has and h.knows.has(card.fault) and r.chance(p.honest):
		_shift(h, SimCar.fault_drop(car, card.fault) * 0.42)
		h.line = "So you know these. %s It is the %s." % [f.ad, f.part.to_lower()]
		return {"effect": "confess", "reveal": card.fault}
	if r.chance(h.stubborn if has else maxf(h.stubborn, p.knows)):
		if h.temper > 1:
			h.temper -= 1
		h.line = r.pick(CALLED)
		return {"effect": "shrug", "bluff": true}
	_shift(h, card.drop)
	_say(h, r, p, "cave")
	return {"effect": "cut", "bluff": true}

static func _shift(h: Dictionary, amount: float) -> void:
	h.limit = maxf(h.low, h.limit - amount)
	h.theirs = maxi(SimCar.round_money(h.limit), SimCar.round_money(h.theirs - amount * 1.05))

# ---------- both ways ----------

## How acceptable your number is to them. 1 or more is a yes.
static func _fit(h: Dictionary, amount: float) -> float:
	return amount / h.limit if h.role == "buy" else h.limit / amount

static func _close(h: Dictionary, price: int) -> void:
	h.over = "deal"
	h.price = price

## Returns {effect: none|deal|counter|insult|leave, ...}.
static func make_offer(h: Dictionary, r: SimRng, p: Dictionary, offer: float) -> Dictionary:
	if h.over:
		return {"effect": "none"}
	var buying: bool = h.role == "buy"
	var amount := SimMath.js_round(offer)
	if amount >= h.theirs if buying else amount <= h.theirs:
		_close(h, int(h.theirs))
		_say(h, r, p, "accept")
		return {"effect": "deal"}
	var c := _fit(h, amount)
	var last: Variant = h.offers[-1] if h.offers else null
	var theirs: float = h.theirs
	h.offers.append(amount)
	if c >= 1.0:
		var gap := absf(theirs - amount) / theirs
		if not h.pushed and gap > 0.04 and r.chance(0.25 + h.stubborn * 0.6):
			h.pushed = true
			h.theirs = SimCar.round_money(amount + (theirs - amount) * 0.5)
			_say(h, r, p, "counter", "ask", money(h.theirs))
			return {"effect": "counter", "close": true}
		_close(h, amount)
		_say(h, r, p, "accept")
		return {"effect": "deal"}
	var repeat: bool = last != null and not (amount > last if buying else amount < last)
	if c < 0.62:
		h.temper -= 2
		_say(h, r, p, "insult")
		return _finish(h, r, p, {"effect": "insult"})
	h.temper -= 2 if repeat else 1
	var k := 0.2 + 0.45 * clampf((c - 0.62) / 0.38, 0.0, 1.0)
	h.theirs = SimCar.round_money(theirs + (h.limit - theirs) * k)
	var near: bool = absf(h.theirs - h.limit) / h.limit < 0.05
	if near and p.has("floor"):
		_say(h, r, p, "floor")
	else:
		_say(h, r, p, "counter", "ask", money(h.theirs))
	return _finish(h, r, p, {"effect": "counter", "near": near})

## Say nothing and let them fill it. Works less well every time.
static func stay_silent(h: Dictionary, r: SimRng, p: Dictionary) -> Dictionary:
	if h.over:
		return {"effect": "none"}
	h.silences += 1
	if r.chance((1.0 - h.stubborn) / h.silences):
		h.theirs = SimCar.round_money(h.theirs + (h.limit - h.theirs) * 0.4)
		_say(h, r, p, "counter", "ask", money(h.theirs))
		return {"effect": "counter"}
	h.temper -= 1
	h.line = "..."
	return _finish(h, r, p, {"effect": "stare"})

## Head for the door. Once, if your last offer was close, they may call you back with a final price.
static func walk_away(h: Dictionary, r: SimRng, _p: Dictionary) -> Dictionary:
	if h.over:
		return {"effect": "none"}
	var best := _fit(h, h.offers[-1]) if h.offers else 0.0
	if not h.walked and best >= 0.8 and r.chance(0.85 - h.stubborn * 0.35):
		h.walked = true
		h.theirs = SimCar.round_money(h.limit * (1.015 if h.role == "buy" else 0.985))
		h.line = "Wait. %s. Final." % money(h.theirs)
		return {"effect": "callback"}
	h.over = "dead"
	h.line = null
	return {"effect": "left"}

static func _finish(h: Dictionary, r: SimRng, p: Dictionary, res: Dictionary) -> Dictionary:
	if h.temper > 0:
		return res
	h.over = "dead"
	_say(h, r, p, "leave")
	return {"effect": "leave"}

# ---------- selling ----------

## Buyers arrive with findings: things their own checks turned up. They raise them one at a time.
static func open_sell(r: SimRng, p: Dictionary, visit: Dictionary) -> Dictionary:
	var limit := minf(visit.max, visit.price)
	var h := _base("sell", p, visit.name, minf(limit * 0.97, visit.price * r.between(0.74, 0.86)), limit)
	h.merge({"sticker": visit.price, "findings": visit.findings.duplicate(), "raised": null, "lies": [], "low": 0})
	_say(h, r, p, "hello")
	return h

## The next thing they bring up, or null. You have to answer it before you can go on.
static func raise_next(h: Dictionary, r: SimRng, p: Dictionary) -> Variant:
	if h.over or h.raised or h.findings.is_empty():
		return null
	h.raised = h.findings.pop_front()
	if h.raised.get("line"):
		h.line = h.raised.line
	else:
		_say(h, r, p, "found", "thing", h.raised.label.to_lower())
	return h.raised

## `how`: own - take something off for it. deny - say it is nothing. explain - you have proof it is harmless.
## When they have seen a car across the road: tell - say what is wrong with that one. papers - show the receipts for yours.
## Returns {effect: none|own|explain|believed|caught|leave}.
static func answer(h: Dictionary, r: SimRng, p: Dictionary, how: String, rep := 40.0) -> Dictionary:
	if not h.raised:
		return {"effect": "none"}
	var f: Dictionary = h.raised
	var rival: bool = f.get("rival") != null
	h.raised = null
	if rival and how == "tell":
		h.temper = mini(h.maxTemper, h.temper + 1)
		h.theirs = SimCar.round_money(minf(h.limit, h.theirs * 1.03))
		h.line = r.pick(TOLD)
		return {"effect": "explain"}
	if rival and how == "papers":
		_cut(h, f, 0.2)
		h.line = r.pick(PAPERS)
		return {"effect": "own"}
	if rival and how == "own":
		_cut(h, f, 0.7)
		h.line = "That is more like it."
		return {"effect": "own"}
	if how == "own":
		_cut(h, f, 0.7)
		h.temper = mini(h.maxTemper, h.temper + 1)
		_say(h, r, p, "explained")
		return {"effect": "own"}
	if how == "explain" and f.benign:
		_say(h, r, p, "explained")
		return {"effect": "explain"}
	var odds := clampf(0.95 - p.skill * 0.75 + (rep - 40.0) / 220.0 - h.lies.size() * 0.15, 0.08, 0.9)
	if not f.benign:
		h.lies.append(f.fault if f.get("fault") != null else f.id)
	if r.chance(odds):
		if rival:
			h.line = "I did have a feeling about that place."
		else:
			_say(h, r, p, "denied")
		return {"effect": "believed"}
	_cut(h, f, 1.15)
	h.temper -= 2
	if rival:
		h.line = "I just drove it. It was fine. Why would you say that?"
	else:
		_say(h, r, p, "caught")
	return _finish(h, r, p, {"effect": "caught"})

static func _cut(h: Dictionary, f: Dictionary, share: float) -> void:
	h.limit = maxf(1.0, h.limit - f.drop * share)
	h.theirs = SimCar.round_money(minf(h.limit, h.theirs - f.drop * share * 0.8))
