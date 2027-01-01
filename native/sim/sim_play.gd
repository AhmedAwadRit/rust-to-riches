class_name SimPlay
extends RefCounted
## The rules that lived in the browser screens instead of in the rule files. They change the saved game too, so they are here,
## where every screen can share them and a test can hold them still. Screens call these first and SimGame for the rest.

# ---------- the magnet ----------

const MAGNET_MINUTES := 4
const MAGNET_STEP := 0.09  # meters to move before it counts as another spot
const MAGNET_HITS := 2     # times it falls off before you know there is filler
const MAGNET_CELL := 0.2   # meters: the size of a spot
const MAGNET_SWEEP := 42   # more different spots than this and you have been round the whole car

## Take the magnet out at a seller's or at the auction. It costs four minutes, once per car.
## `l` is a listing, or a lot in g.auction.lots.
static func magnet_out(g: Dictionary, l: Dictionary) -> Dictionary:
	if l.car.known.magnet or l.get("magnetOut", false):
		return {"ok": true}
	var clock: Dictionary = g.auction if l.has("limits") else l
	if clock.left < MAGNET_MINUTES:
		return {"ok": false, "why": "Not enough time left for that." if l.has("limits") else "They are out of patience for that."}
	clock.left -= MAGNET_MINUTES
	l.magnetOut = true
	return {"ok": true}

## You have been over the paint with it, or it fell off twice. From here on rust under the paint is something you know about.
static func magnet_done(car: Dictionary) -> void:
	car.known.magnet = true

# ---------- what it will cost ----------

## The repair bill as far as you can tell: {lo, hi, hlo, hhi}, money and hours. Suspicions make the gap.
static func bill(car: Dictionary) -> Dictionary:
	var lo := 0.0
	var hi := 0.0
	var hlo := 0.0
	var hhi := 0.0
	for f: String in car.known.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.fixable and not x.benign:
			var cost := SimCar.part_cost(car, f)
			lo += cost
			hi += cost
			hlo += x.hours
			hhi += x.hours
	for s: Dictionary in SimCar.suspicions(car):
		var costs: Array = s.causes.map(func(f: String) -> float: return 0.0 if SimFaults.FAULTS[f].benign else float(SimCar.part_cost(car, f)))
		var hours: Array = s.causes.map(func(f: String) -> float: return 0.0 if SimFaults.FAULTS[f].benign else float(SimFaults.FAULTS[f].hours))
		if costs:
			lo += costs.min()
			hi += costs.max()
			hlo += hours.min()
			hhi += hours.max()
	var m: Dictionary = car.body.metrics
	var rot: float = (m.rust + (m.hidden if car.known.magnet else 0.0)) * 100.0
	var body: float = rot * 1.4 * 2.1 * SimModels.MODELS[car.model].parts
	var dents: int = car.body.dents.filter(func(d: Dictionary) -> bool: return d["out"] < 1).size()
	var body_hours: float = rot * 1.4 * 0.16 + m.dirt * 0.8 + dents * 0.4
	return {"lo": lo + body, "hi": hi + body, "hlo": hlo + body_hours, "hhi": hhi + body_hours}

## What you could still do to it before you sell it, going by what you know, and what each of these adds to the price:
## {now, done, lines: [{id, label, cost, hours, gain}]}, the ones that pay best first. `now` and `done` are what it should fetch, as it stands and with all of it done.
static func work_left(g: Dictionary, car: Dictionary) -> Dictionary:
	var parts: float = SimModels.MODELS[car.model].parts
	var now := _fetch(g, car)
	var all := _copy(car)
	var lines := []
	var put := func(id: String, label: String, cost: float, hours: float, work: Callable) -> void:
		var c := _copy(car)
		work.call(c)
		work.call(all)
		var gain := _fetch(g, c) - now
		if gain >= 1.0:
			lines.append({"id": id, "label": label, "cost": cost, "hours": hours, "gain": gain})
	for f: String in car.known.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.fixable and not x.benign and SimCar.has_fault(car, f):
			var cost := SimCar.part_cost(car, f)
			put.call(f, x.name, cost, x.hours, func(c: Dictionary) -> void:
				c.signs.erase(f)
				SimGame._look_again(c, f)
				c.known.fitted[f] = {"source": "new", "day": g.day}
				c.receipts.append({"id": f, "part": x.part, "source": "new", "bonus": SimGame.receipt_for(c, f, "new", cost)}))
	var m: Dictionary = car.body.metrics
	if m.dirt > 0.05:
		put.call("wash", "Wash it", 0.0, m.dirt * 0.8, func(c: Dictionary) -> void: c.body.metrics.dirt = 0.0)
	var t := SimGame.BODY_TOOLS
	var grind: float = t.grinder.per * (0.5 if g.tools.has("sander") else 1.0)
	var booth := 0.5 if g.tools.has("booth") else 1.0
	var prime: float = t.primer.per * booth
	var spray: float = t.paint.per * booth
	var rot: float = (m.rust + (m.hidden if car.known.magnet else 0.0)) * 140.0 # percent of the body, and the edges round it
	var bare: float = rot + m.bare * 140.0
	var paint: float = bare + m.primer * 140.0
	if paint > 0.3:
		put.call("body", "Grind off the rust and paint it" if rot > 0.3 else "Paint the bare spots", (bare * t.primer.cost + paint * t.paint.cost) * parts, rot * grind + bare * prime + paint * spray, func(c: Dictionary) -> void:
			var k: Dictionary = c.body.metrics
			k.merge({"rust": 0.0, "bare": 0.0, "primer": 0.0}, true)
			if c.known.magnet:
				k.hidden = 0.0)
	var dents: int = car.body.dents.filter(func(d: Dictionary) -> bool: return d["out"] < 1).size()
	if dents:
		put.call("dents", "Pull the dent" if dents == 1 else "Pull the %d dents" % dents, 0.0, dents * 0.4, func(c: Dictionary) -> void: c.body.dents = [])
	if m.get("patchy", 0.0) > 0.02:
		put.call("respray", "Spray all of it one color", 100.0 * t.paint.cost * parts, 100.0 * spray, func(c: Dictionary) -> void: c.body.metrics.merge({"patchy": 0.0, "fresh": 1.0}, true))
	return {"now": now, "done": _fetch(g, all), "lines": SimMath.sorted_by(lines, func(l: Dictionary) -> float: return l.gain - l.cost, true)}

## What mending this fault brings once everything else is in order, and what the part costs. While a car has other faults, one repair alone may seem to
## bring nothing; at the end is where it counts.
static func worth(g: Dictionary, car: Dictionary, f: String) -> Dictionary:
	var whole := _mended(g, car, "")
	var without := _mended(g, car, f)
	return {"gain": _fetch(g, whole) - _fetch(g, without), "cost": SimCar.part_cost(car, f)}

## The car with everything put right that you know of, except for one fault.
static func _mended(g: Dictionary, car: Dictionary, but: String) -> Dictionary:
	var c := _copy(car)
	for f: String in car.known.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if f != but and x.fixable and not x.benign and SimCar.has_fault(car, f):
			c.signs.erase(f)
			SimGame._look_again(c, f)
			c.known.fitted[f] = {"source": "new", "day": g.day}
			c.receipts.append({"id": f, "part": x.part, "source": "new", "bonus": SimGame.receipt_for(c, f, "new", SimCar.part_cost(car, f))})
	c.body.dents = []
	c.body.metrics.merge({"dirt": 0.0, "rust": 0.0, "bare": 0.0, "primer": 0.0}, true)
	return c

## What it should fetch as it stands, if you tell people all you know. The card and the sign in the window both say this.
static func fetch(g: Dictionary, car: Dictionary) -> float:
	return _fetch(g, car)

## A sign nobody can explain costs you more than most causes do. What you would get more, at the least, if you knew which of `causes` it is.
static func known_gain(g: Dictionary, car: Dictionary, causes: Array) -> float:
	var now := _fetch(g, car)
	var least := INF
	for f: String in causes:
		if car.known.cleared.has(f):
			continue
		var c := _copy(car) # as if it were this one. Whether it is stays a secret of the car
		c.signs[f] = SimFaults.FAULTS[f].signs.keys()
		c.known.proven.append(f)
		least = minf(least, _fetch(g, c) - now)
	return least if least < INF else 0.0

static func _fetch(g: Dictionary, car: Dictionary) -> float:
	return SimGame.asking(g, car, SimGame.admissible(car).map(func(a: Dictionary) -> String: return a.id))

## A car to try things on. The painted skin is not copied: it is big, and the price does not look at it.
static func _copy(car: Dictionary) -> Dictionary:
	var c := car.duplicate()
	for k: String in ["signs", "known", "receipts"]:
		c[k] = car[k].duplicate(true)
	c.body = car.body.duplicate()
	c.body.metrics = car.body.metrics.duplicate()
	return c

## The most you could pay and still get your money and your time back.
static func break_even(g: Dictionary, car: Dictionary) -> float:
	var b := bill(car)
	return SimGame.resale(g, car) - (b.lo + b.hi) / 2.0 - ((b.hlo + b.hhi) / 2.0) * SimCar.LABOR_RATE

# ---------- talking ----------

static func person_of(h: Dictionary) -> Dictionary:
	return SimPeople.SELLERS[h.person] if h.role == "buy" else SimPeople.BUYERS[h.person]

## Start talking to a seller. Pass the talk `h` to the calls below until h.over.
static func open_buy(g: Dictionary, l: Dictionary) -> Dictionary:
	var h: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimHaggle.open_buy(r, SimPeople.SELLERS[l.seller], l, l.car))
	h.discussed = []
	return h

## Start talking to a buyer you have met. If they found something, they open with it.
static func open_sell(g: Dictionary, visit: Dictionary) -> Dictionary:
	var h: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimHaggle.open_sell(r, SimPeople.BUYERS[visit.buyer], visit))
	h.discussed = []
	if h.findings:
		_raise(g, h)
	return h

static func _raise(g: Dictionary, h: Dictionary) -> void:
	SimGame.with_rng(g, func(r: SimRng) -> Variant: return SimHaggle.raise_next(h, r, person_of(h)))

## The number your marker starts on, and how far it goes either way.
static func first_offer(h: Dictionary) -> int:
	return SimCar.round_money(h.theirs * 0.65) if h.role == "buy" else int(h.sticker)

static func offer_range(h: Dictionary) -> Dictionary:
	return {"lo": h.start * 0.2, "hi": h.start * 1.06} if h.role == "buy" else {"lo": h.start * 0.62, "hi": h.sticker * 1.05}

## What you can argue with: proof and suspicions, then a bluff for every weak spot you know of and have not looked at.
static func cards(g: Dictionary, car: Dictionary) -> Array:
	return SimHaggle.evidence_cards(car) + SimNotebook.bluffs(g, car)

## Play one of the cards. A confession goes straight into what you know. Adds `learned`, new weak spots for the notebook.
static func play(g: Dictionary, h: Dictionary, card: Dictionary, car: Dictionary) -> Dictionary:
	var res: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimHaggle.play_card(h, r, person_of(h), card, car))
	res.learned = []
	var admitted: Variant = res.get("reveal")
	if admitted and not car.known.proven.has(admitted):
		car.known.proven.append(admitted)
		res.learned = SimNotebook.learn(g, car)
	return res

## kind: offer (with your number), silence or walk. A buyer who has more on their list brings it up three times out of four.
## The browser rolled that last one on its own dice. Here it is on the saved ones, so a reload changes nothing.
static func move(g: Dictionary, h: Dictionary, kind: String, amount := 0.0) -> Dictionary:
	if kind == "offer" and h.role == "buy":
		if amount > g.cash:
			return {"effect": "none", "why": "You have %s." % SimHaggle.money(g.cash)}
		if not SimGame.has_room(g):
			return {"effect": "none", "why": "No free bay to put it in."}
	var p := person_of(h)
	var r := SimRng.of(g)
	var res := SimHaggle.make_offer(h, r, p, amount) if kind == "offer" else SimHaggle.stay_silent(h, r, p) if kind == "silence" else SimHaggle.walk_away(h, r, p)
	if h.role == "sell" and not h.over and h.findings and r.chance(0.75):
		SimHaggle.raise_next(h, r, p)
	r.keep(g)
	return res

## What you can answer to the thing they just raised: own, explain, deny, and about Rico's car also tell and papers.
static func replies(g: Dictionary, h: Dictionary, car: Dictionary) -> Array:
	var f: Variant = h.raised
	if not f:
		return []
	if f.get("rival") == null:
		return ["own", "explain", "deny"] if f.benign and car.known.proven.has(f.fault) else ["own", "deny"]
	var out := ["own"]
	var l: Variant = SimMath.by_id(g.rival.lot, f.rival)
	var dirt: bool = l != null and SimRival.dirt_on(l).size() > 0
	if dirt:
		out.push_front("tell")
	if car.receipts.any(func(x: Dictionary) -> bool: return x.source != "scrap"):
		out.append("papers")
	return out if dirt else out + ["deny"]

## Answer it. Getting caught costs your name three points on the spot. Rico hears about it when you talk about Rico's cars.
static func reply(g: Dictionary, h: Dictionary, how: String) -> Dictionary:
	var f: Variant = h.raised
	if not f:
		return {"effect": "none"}
	h.discussed.append(f.fault)
	var res: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimHaggle.answer(h, r, person_of(h), how, g.rep))
	if f.get("rival") != null:
		if how == "tell":
			SimRival.burn(g, f.rival)
		elif how == "deny":
			SimRival.anger(g, 6)
	if res.effect == "caught":
		g.rep = maxf(0.0, g.rep - 3)
	return res

## The talk with a seller is over. A deal buys the car. No deal and the ad is gone; Rico only stops talking for the day.
static func settle_buy(g: Dictionary, l: Dictionary, h: Dictionary) -> Dictionary:
	if h.over == "deal":
		var res := SimGame.buy(g, l, h.price)
		if res.ok:
			take_slot(g, l.car)
		return res
	if l.get("rico", false):
		l.cold = g.day
		l.left = null
	else:
		l.dead = true
		g.listings = SimMath.without(g.listings, l)
	return {"ok": false, "why": ""}

static func settle_sell(g: Dictionary, car: Dictionary, h: Dictionary) -> Dictionary:
	return SimGame.sell(g, car, h.price, h) if h.over == "deal" else {}

## The first free place, 0 and up. A car keeps the same number in the bay and on the lot.
static func take_slot(g: Dictionary, car: Dictionary) -> int:
	car.slot = null
	var used: Array = g.cars.map(func(c: Dictionary) -> Variant: return c.get("slot"))
	var i := 0
	while used.has(i):
		i += 1
	car.slot = i
	return i

# ---------- the workshop ----------

const DENT_HOURS := 0.4

## A dent has popped. `i` is its place in car.body.dents.
static func pop_dent(g: Dictionary, car: Dictionary, i: int) -> void:
	car.body.dents[i]["out"] = 1
	g.used += DENT_HOURS
	car.hours += DENT_HOURS

## One stroke with a body tool that changed `pct` percent of the body. `dry` is true when that was the last of your money.
static func stroke(g: Dictionary, car: Dictionary, tool: String, pct: float) -> Dictionary:
	var c := SimGame.body_work(g, car, tool, pct)
	if tool == "paint":
		painted(g, car)
	c.dry = g.cash < 0 and c.cost > 0
	if c.dry:
		g.cash = 0
	return c

## Remember when it was sprayed. For a car without a surface, rust underneath starts coming back three days after this. In the booth it is worth more.
static func painted(g: Dictionary, car: Dictionary) -> void:
	car.body.covered = g.day
	if car.body.get("paint") == null:
		car.body.paint = car.color
	if g.tools.has("booth"):
		car.body.booth = true

## Pay the kid to do what is `left` for this tool, in percent. They stop at closing time: `share` is how much of it got done.
## The caller finishes that share on the surface and measures it.
static func hire(g: Dictionary, car: Dictionary, tool: String, left: float) -> Dictionary:
	var q := SimGame.helper_quote(g, car, tool, left)
	if q.cost > g.cash:
		return {"ok": false, "why": "It costs %s." % SimHaggle.money(q.cost)}
	if SimGame.hours_left(g) <= 0:
		return {"ok": false, "why": "The day is over."}
	var share: float = minf(1.0, SimGame.hours_left(g) / maxf(0.01, q.hours))
	g.used += q.hours * share
	car.hours += q.hours * share
	g.cash -= q.cost * share
	car.spent += q.cost * share
	if tool == "paint":
		painted(g, car)
	return {"ok": true, "share": share, "hours": q.hours * share, "cost": q.cost * share}

# ---------- the auction ----------

## The bidding on a lot starts. Nobody gets to look any more, and leaving now means somebody else has the car.
static func start_lot(g: Dictionary, lot: Dictionary) -> Dictionary:
	g.auction.left = 0
	lot.done = "gone"
	var rico := SimRival.rival_at(g)
	return SimAuction.open_lot(lot, rico.purse, rico.spite)

## The next thing that happens in the room. Remembers whether Rico wanted this one.
static func beat(g: Dictionary, a: Dictionary) -> Dictionary:
	var e: Dictionary = SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimAuction.beat(a, r))
	if e.type == "bid" and e.who == "rival":
		a.rico = true
	return e

static func bid(g: Dictionary, a: Dictionary, jump := false) -> Dictionary:
	if not SimGame.has_room(g):
		return {"ok": false, "why": "No free bay to put it in."}
	return SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimAuction.jump(a, g.cash, r)) if jump else SimAuction.bid(a, g.cash)

## The hammer is down: money and car change hands. {won, to: null|"you"|bidder, price, spite: Rico paid too much on purpose, had: [what was wrong]}.
## `had` is only for a car that went to somebody else. That is how you learn to read the room.
static func hammer(g: Dictionary, a: Dictionary) -> Dictionary:
	var lot: Dictionary = a.lot
	var car: Dictionary = lot.car
	var out := {"won": a.high == "you", "to": a.high, "price": a.price, "spite": a.high == "rival" and a.price > a.limits.rival, "had": []}
	if out.won:
		if SimGame.buy_lot_car(g, lot, a.price).ok:
			take_slot(g, car)
			if a.get("rico", false):
				SimRival.anger(g, 5)
		return out
	lot.done = a.high if a.high != null else "unsold"
	lot.price = a.price
	out.had = SimCar.real_faults(car).map(func(f: String) -> String: return SimFaults.FAULTS[f].name)
	if car.body.metrics.hidden > 0.02:
		out.had.append("Rust under the paint")
	# The paint goes on after you have had your last look at it.
	if a.high == "rival":
		SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimRival.rival_wins(g, r, lot, a.price))
	return out

# ---------- words for numbers ----------

static func rep_word(g: Dictionary) -> String:
	for x: Array in [[12, "Crook"], [28, "Dodgy"], [48, "Nobody knows you"], [68, "Decent"], [88, "Trusted"]]:
		if g.rep < x[0]:
			return x[1]
	return "People drive two hours to buy from you"

## What to say about an asking price next to what it should fetch.
static func price_word(price: float, fair: float) -> String:
	var k := price / fair
	return "Nobody will drive over for that." if k > 1.22 else "Ambitious. Leaves room to come down, if anyone shows up." if k > 1.1 \
		else "About right for what people will see." if k > 0.94 else "Cheap. This will move fast." if k > 0.8 else "You are giving it away."
