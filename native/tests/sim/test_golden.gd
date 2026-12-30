extends RefCounted
## The native rules against the browser game. make_golden.mjs played 35 games through the browser rules and wrote down every step.
## Here the same steps go through the GDScript rules, and what comes out has to be the same: the answer to every step, everything the step
## changed, and once a day the whole saved game with the order of its keys. Numbers to 1e-6.

const T := preload("res://tests/t.gd")

static var _gold := {}

func _data() -> Dictionary:
	if not _gold:
		var zipped := FileAccess.get_file_as_bytes("res://tests/sim/golden.json.gz")
		_gold = JSON.parse_string(zipped.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())
	return _gold

# ---------- comparing ----------

## Where two values differ first, as words, or "". `strict` is for the saved game: the same keys in the same order.
## A key the browser left out may be there when it is null or false, which is what the rules take it for.
static func differ(want: Variant, got: Variant, strict := false, at := "") -> String:
	if want is int or want is float:
		return "" if (got is int or got is float) and absf(want - got) <= 1e-6 * maxf(1.0, absf(want) * 1e-3) else "%s: want %s, got %s" % [at, want, got]
	if want is Dictionary and got is Dictionary:
		for k: Variant in want:
			if not got.has(k) and want[k] != null:
				return "%s: no %s" % [at, k]
			var d := differ(want[k], got.get(k), strict, "%s.%s" % [at, k])
			if d:
				return d
		for k: Variant in got:
			if not want.has(k) and got[k] != null and not is_same(got[k], false):
				return "%s: %s is extra (%s)" % [at, k, got[k]]
		# A key written as x.id is a StringName and one written as x["id"] a String. They are the same key, and the same text in a save.
		if strict and want.keys().map(str) != got.keys().map(str).filter(func(k: String) -> bool: return want.has(k)):
			return "%s: keys in another order: want %s, got %s" % [at, want.keys(), got.keys()]
		return ""
	if want is Array and got is Array:
		if want.size() != got.size():
			return "%s: want %d, got %d: %s / %s" % [at, want.size(), got.size(), str(want).left(200), str(got).left(200)]
		for i in want.size():
			var d := differ(want[i], got[i], strict, "%s[%d]" % [at, i])
			if d:
				return d
		return ""
	return "" if typeof(want) == typeof(got) and want == got else "%s: want %s, got %s" % [at, str(want).left(200), str(got).left(200)]

static func _reach(state: Dictionary, path: Array) -> Variant:
	var at: Variant = state
	for k: Variant in path:
		at = at[k]
	return at

# ---------- one game, played again ----------

class Replay:
	var g := {}
	var l: Dictionary
	var h: Variant = null
	var a: Variant = null
	var visit: Dictionary
	var car: Dictionary

	func lists() -> Array:
		return g.listings + g.rival.lot + (g.auction.lots if g.auction else [])

	func listing(id: Variant) -> Dictionary:
		return SimMath.by_id(lists(), id)

	func car_of(id: Variant) -> Dictionary:
		return SimMath.by_id(g.cars + lists().map(func(x: Dictionary) -> Dictionary: return x.car), id)

	## The same stand-in for a car's surface as in make_golden.mjs.
	static func bubble(c: Dictionary, r: SimRng) -> Variant:
		var k := r.whole(1, 1000000000)
		if k % 3 == 0:
			return null
		var m: Dictionary = c.body.metrics.duplicate()
		var back: float = m.hidden * (0.1 + (k % 7) / 50.0)
		m.hidden -= back
		m.rust += back
		return m

	func act(op: String, x: Dictionary) -> Variant:
		match op:
			"new":
				g = SimGame.new_game(x.seed)
			"load":
				# Through the front door: a save as the browser wrote it.
				var res := SimSave.from_browser(x.text)
				if not res.ok:
					return {"refused": res.why}
				g = res.g
			"set":
				_at(x.path.slice(0, -1))[x.path[-1]] = x.value.duplicate(true) if x.value is Dictionary or x.value is Array else x.value
			"gift":
				var id := "x%d" % g.nextId
				g.nextId += 1
				var c := SimCar.create(SimRng.make(x.seed), x.model, id, x.rough)
				if x.has("signs"):
					c.signs = x.signs.duplicate(true)
				c.body.merge(x.get("body", {}).duplicate(true), true)
				if not x.get("body", {}).has("metrics"):
					c.body.metrics = SimCar.estimate_metrics(c)
				c.merge({"status": "bay"}, true)
				c.merge(x.get("more", {}).duplicate(true), true)
				g.cars.append(c)
			"metrics":
				var b: Dictionary = car_of(x.car).body
				b.metrics = x.m.duplicate()
				if x.has("map"):
					b.map = x.map
			"visit":
				var res := SimGame.start_visit(g, x.id)
				if res.ok:
					l = res.listing
				return res
			"check":
				return SimGame.check_listing(g, l, x.check)
			"magnet":
				return SimPlay.magnet_out(g, listing(x.id))
			"magnet_done":
				SimPlay.magnet_done(car_of(x.car))
			"buy":
				return SimGame.buy(g, listing(x.id), x.price)
			"talk":
				h = SimPlay.open_buy(g, l)
			"play":
				var card: Dictionary = SimPlay.cards(g, l.car)[x.i]
				var res := {"card": card}
				res.merge(SimPlay.play(g, h, card, l.car))
				return res
			"move":
				return SimPlay.move(g, h, x.kind, x.get("amount", 0.0))
			"settle_buy":
				var res := SimPlay.settle_buy(g, l, h)
				h = null
				return res
			"meet":
				var res := SimGame.start_buyer(g, x.id)
				if res.ok:
					visit = res.visit
					car = res.car
				return res
			"open_sell":
				h = SimPlay.open_sell(g, visit)
				return {"replies": SimPlay.replies(g, h, car)}
			"reply":
				var res := SimPlay.reply(g, h, x.how)
				res.replies = SimPlay.replies(g, h, car)
				return res
			"settle_sell":
				var res := SimPlay.settle_sell(g, car, h)
				h = null
				return res
			"sell":
				return SimGame.sell(g, car_of(x.car), x.price, x.h)
			"check_own":
				return SimGame.check_own(g, car_of(x.car), x.check)
			"fit":
				return SimGame.fit_part(g, car_of(x.car), x.fault, x.source, x.care)
			"stroke":
				return SimPlay.stroke(g, car_of(x.car), x.tool, x.pct)
			"hire":
				return SimPlay.hire(g, car_of(x.car), x.tool, x.left)
			"dent":
				SimPlay.pop_dent(g, car_of(x.car), x.i)
			"list":
				return SimGame.list_for_sale(g, car_of(x.car), x.price, x.told)
			"unlist":
				SimGame.unlist(g, car_of(x.car))
			"scrap":
				return {"got": SimGame.scrap_car(g, car_of(x.car))}
			"tool":
				return SimGame.buy_tool(g, x.id)
			"bay":
				return SimGame.upgrade_bay(g)
			"building":
				return SimGame.buy_lot(g)
			"comeback":
				return SimGame.answer_comeback(g, x.id, x.pay)
			"new_order":
				var o: Variant = SimGame.with_rng(g, func(r: SimRng) -> Variant: return SimOrders.new_order(g, r, x.client))
				if o:
					g.orders.append(o)
			"take":
				return SimGame.take_order(g, x.id)
			"ask_more":
				return SimGame.ask_more(g, x.id)
			"drop":
				SimGame.drop_order(g, x.id)
			"deliver":
				return SimGame.deliver(g, SimMath.by_id(g.orders, x.id), car_of(x.car))
			"enter":
				return SimGame.enter_auction(g)
			"check_lot":
				return SimGame.check_lot(g, g.auction.lots[x.i], x.check)
			"start_lot":
				a = SimPlay.start_lot(g, g.auction.lots[x.i])
			"bid":
				return SimPlay.bid(g, a, x.get("far", false))
			"tell":
				return SimAuction.tell(a, SimPlay.cards(g, a.lot.car)[x.i])
			"beat":
				return SimPlay.beat(g, a)
			"hammer":
				var res := SimPlay.hammer(g, a)
				a = null
				return res
			"night":
				return SimGame.end_day(g, bubble) if x.get("bubble", false) else SimGame.end_day(g)
			"facts":
				return facts(car_of(x.car))
			"state":
				return state()
			_:
				return {"unknown step": op}
		return null

	func _at(path: Array) -> Variant:
		var at: Variant = g
		for k: Variant in path:
			at = at[k]
		return at

	## Every number the screens show about one car.
	func facts(c: Dictionary) -> Dictionary:
		var demand := SimGame.demand_for(g, c.model)
		var admit := SimGame.admissible(c)
		var offer: Variant = SimRival.rival_offer(g, c)
		return {
			"your": SimCar.your_estimate(c, demand), "real": SimCar.true_worth(c), "most": SimCar.appraise(c, {"demand": demand, "fuss": 1.3, "faults": c.known.proven, "symptoms": c.known.seen}),
			"clean": SimCar.clean_value(c), "scrap": SimGame.scrap_quote(c), "trust": SimGame.trust(g, c), "resale": SimGame.resale(g, c),
			"ask": [SimGame.asking(g, c, []), SimGame.asking(g, c, admit.map(func(x: Dictionary) -> String: return x.id))], "admit": admit,
			"bill": SimPlay.bill(c), "even": SimPlay.break_even(g, c), "cards": SimPlay.cards(g, c), "sus": SimCar.suspicions(c), "active": SimCar.active_symptoms(c), "spots": SimNotebook.spots(g, c),
			"next": SimFaults.FAULTS.keys().map(func(f: String) -> Array: return [SimNotebook.next_check(g, c, f), SimNotebook.next_check(g, c, f, false)]),
			"minutes": SimFaults.CHECKS.keys().map(func(x: String) -> int: return SimNotebook.minutes(g, c, x)),
			"offer": offer.id if offer else null,
			"orders": g.orders.filter(func(o: Dictionary) -> bool: return o.model == c.model).map(func(o: Dictionary) -> Array: return [SimOrders.fits(o, c), SimOrders.needs(o, c), SimOrders.off_list(o, c)]),
			"room": SimAuction.BIDDERS.values().map(func(b: Dictionary) -> int: return SimAuction.limit_for(b, c, 1, SimRng.make(5))),
		}

	func state() -> Dictionary:
		var models: Array = SimModels.MODELS.keys()
		return {
			"rank": SimGame.rank_of(g), "flip": SimGame.first_flip(g), "auction": SimGame.auction_in(g), "worth": SimGame.net_worth(g), "left": SimGame.hours_left(g), "room": SimGame.has_room(g), "bay": SimGame.bay_info(g).name,
			"mood": SimRival.mood(g), "arrived": SimRival.arrived(g), "trading": SimRival.trading(g), "rival": SimRival.rival_at(g), "rep": SimPlay.rep_word(g),
			"demand": models.map(func(m: String) -> float: return SimGame.demand_for(g, m)), "offers": SimOrders.offers(g).size(), "taken": SimOrders.taken(g).map(func(o: Dictionary) -> int: return SimOrders.days_left(g, o)),
			"dirt": g.rival.lot.map(SimRival.dirt_on), "can": SimFaults.CHECKS.keys().map(func(x: String) -> bool: return SimGame.can_check(g, x)),
			"habits": models.map(func(m: String) -> Array: return [SimNotebook.habits(g, m), SimNotebook.mastered(g, m)]),
		}

## Results name the things that are in the saved game already by their id.
static func _brief(r: Variant) -> Variant:
	if not r is Dictionary:
		return null
	var out := {}
	for k: String in r:
		if k in ["car", "listing", "auction", "order", "visit"] and r[k] is Dictionary:
			out[k] = r[k].get("id", r[k].get("day"))
		else:
			out[k] = r[k]
	return out

## One change as make_golden.mjs wrote it: ["s", path, value] set, ["d", path] delete, ["x", path, at, how many, new ones] splice.
static func _edit(state: Dictionary, e: Array) -> void:
	var path: Array = e[1]
	match e[0]:
		"s":
			_reach(state, path.slice(0, -1))[path[-1]] = e[2]
		"d":
			_reach(state, path.slice(0, -1)).erase(path[-1])
		"x":
			var list: Array = _reach(state, path)
			var tail := list.slice(e[2] + e[3])
			list.resize(e[2])
			list.append_array(e[4])
			list.append_array(tail)

func _play(tape: Dictionary) -> int:
	var p := Replay.new()
	var want := {"g": null, "h": null, "a": null}
	for i in tape.steps.size():
		var step: Array = SimSave.tidy(tape.steps[i])
		var op: String = step[0]
		var where := "%s, step %d (%s %s)" % [tape.name, i + 1, op, str(step[1]).left(120)]
		var got: Variant = _brief(p.act(op, step[1]))
		var now := {"g": p.g, "h": p.h, "a": p.a}
		if p.a:
			now.a = p.a.duplicate()
			now.a.lot = p.a.lot.id
		var wrong := differ(step[2] if step.size() > 2 else null, got, false, "answer")
		# First everything the step changed, then compare those places. In between the two would not match.
		var edits: Array = step[3] if step.size() > 3 else []
		for e: Array in edits:
			_edit(want, e)
		if want.h and want.h.get("line") == "@mended":
			T.check(p.h.line.length() > 10 and not "undefined" in p.h.line and not "null" in p.h.line, where + ": the mended line reads " + p.h.line)
			want.h.line = p.h.line
		for e: Array in edits:
			if wrong:
				break
			var path: Array = e[1].slice(0, -1) if e[0] == "d" else e[1]
			wrong = differ(_reach(want, path), _reach(now, path), path[0] == "g", ".".join(path.map(str)))
		if not wrong and (op in ["night", "new", "load"] or i == tape.steps.size() - 1):
			wrong = differ(want, now, true)
		if not T.check(not wrong, "%s: %s" % [where, wrong]):
			return i
	return tape.steps.size()

func test_games() -> void:
	var steps := 0
	for tape: Dictionary in _data().tapes:
		steps += _play(tape)
	print("  %d games, %d steps the same as the browser game" % [_data().tapes.size(), steps])

# ---------- the small things ----------

func test_dice() -> void:
	for x: Dictionary in _data().rng:
		var r := SimRng.make(int(x.seed))
		var same := true
		for want: float in x.raw:
			same = same and r.next() * 4294967296.0 == want
		T.check(same, "seed %d: every throw the same to the last bit" % x.seed)
		T.check(r.state == int(x.state) & SimRng.BITS, "seed %d: ends on the same number" % x.seed)
		var q := SimRng.make(int(x.seed))
		var mixed := [q.whole(-5, 5), q.whole(1, 1000000000), q.between(-2, 3), q.chance(0.5), q.pick(["a", "b", "c"]), q.shuffle([1, 2, 3, 4, 5, 6, 7]), q.weighted(["x", "y", "z"], func(k: String) -> float: return {"x": 0.0, "y": 2.0, "z": 1.0}[k])]
		var wrong := differ(x.mixed, mixed)
		T.check(not wrong, "seed %d: %s" % [x.seed, wrong])

func test_cars() -> void:
	for x: Dictionary in _data().cars:
		var r := SimRng.make(int(x.seed))
		var car := SimCar.create(r, x.model, x.id, x.rough)
		var wrong := differ(x.car, car, true, "car")
		var order := r.shuffle(SimFaults.CHECKS.keys())
		var found := order.map(func(c: String) -> Array:
			var f := SimCar.run_check(car, c)
			return [c, f.seen, f.proven, f.cleared])
		for pair: Array in [[x.found, found], [x.worth, SimCar.true_worth(car)], [x.your, SimCar.your_estimate(car, 1.1)]]:
			wrong = wrong if wrong else differ(pair[0], pair[1])
		T.check(not wrong, "%s from seed %d: %s" % [x.model, x.seed, wrong])

func test_money() -> void:
	for x: Array in _data().money:
		T.check(SimHaggle.money(x[0]) == x[1], "%s is written %s, not %s" % [x[0], x[1], SimHaggle.money(x[0])])
	for x: Array in _data().round:
		T.check(SimCar.round_money(x[0]) == int(x[1]), "%s rounds to %s, not %s" % [x[0], x[1], SimCar.round_money(x[0])])

func test_tables() -> void:
	var t: Dictionary = _data().tables
	var mine := {
		"FAULTS": SimFaults.FAULTS, "SYMPTOMS": SimFaults.SYMPTOMS, "CHECKS": SimFaults.CHECKS, "TOOLS": SimFaults.TOOLS, "MODELS": SimModels.MODELS, "SELLERS": SimPeople.SELLERS, "BUYERS": SimPeople.BUYERS,
		"BIDDERS": SimAuction.BIDDERS, "AREAS": SimOrders.AREAS, "CLIENTS": SimOrders.CLIENTS, "BAYS": SimGame.BAYS, "RANKS": SimGame.RANKS, "SOURCES": SimGame.SOURCES, "BODY_TOOLS": SimGame.BODY_TOOLS,
		"numbers": {
			"DAY_HOURS": SimGame.DAY_HOURS, "VISIT_HOURS": SimGame.VISIT_HOURS, "BUYER_HOURS": SimGame.BUYER_HOURS, "RIVAL_HOURS": SimGame.RIVAL_HOURS, "RENT_EVERY": SimGame.RENT_EVERY, "LOT_PRICE": SimGame.LOT_PRICE,
			"AUCTION_HOURS": SimGame.AUCTION_HOURS, "AUCTION_EVERY": SimGame.AUCTION_EVERY, "AUCTION_FIRST": SimGame.AUCTION_FIRST, "AUCTION_MINUTES": SimGame.AUCTION_MINUTES,
			"SHOP_CHECK_HOURS": SimGame.SHOP_CHECK_HOURS, "WEAK_BONUS": SimGame.WEAK_BONUS, "HELPER_RATE": SimGame.HELPER_RATE,
		},
	}
	for name: String in t:
		var wrong := differ(SimSave.tidy(t[name]), mine[name], true, name)
		T.check(not wrong, wrong)

# ---------- the surface of a car ----------

func test_surface() -> void:
	var x: Dictionary = SimSave.tidy(_data().surface)
	var layout := SimSurface.build_layout(PackedFloat32Array(x.tris), PackedByteArray(x.parts), x.names)
	T.check(layout.valid.size() == x.texels and _sum(layout.valid) == x.layout, "the same texels, %d of them" % x.texels)
	for i in x.runs.size():
		var run: Dictionary = x.runs[i]
		var lay := layout.duplicate()
		if run.hide:
			var open := PackedByteArray()
			open.resize(SimSurface.W * SimSurface.H)
			open.fill(1)
			for n in layout.valid.size():
				if n % 9 == 0:
					open[layout.valid[n]] = 0
			lay.open = open
			lay.openCount = layout.valid.size() - ceili(layout.valid.size() / 9.0)
		var car := SimCar.create(SimRng.make(run.seed), "sedan", "a", 0.8)
		car.body.merge(run.body, true)
		var s := SimSurface.new(lay)
		s.generate(car, x.info)
		var wrong := differ(run.start, {"sum": _sum(s.data), "m": s.measure(car)}, false, "start")
		if not wrong and car.body.oddCount != run.odd:
			wrong = "odd texels: want %s, got %s" % [run.odd, car.body.oddCount]
		for step: Array in run.steps:
			if wrong:
				break
			var got := [step[0], step[1], _work(s, car, step[0], step[1]), _sum(s.data), s.measure(car), car.body.mismatch, ["washer", "grinder", "primer", "paint"].map(func(t: String) -> float: return s.left(t))]
			wrong = differ(step, got, false, "%s %s" % [step[0], step[1]])
		T.check(not wrong, "surface %d: %s" % [i + 1, wrong])
		T.check(s.encode() == run.code, "surface %d: packs into the same text" % (i + 1))
		var back := SimSurface.new(lay)
		T.check(back.decode(run.code) and _sum(back.data) == run.back, "surface %d: and out of it again" % (i + 1))
		T.check(not back.decode("AAAA"), "a map for another car is refused")

func _work(s: SimSurface, car: Dictionary, op: String, a: Dictionary) -> Variant:
	match op:
		"sweep":
			var pct := 0.0
			var rust := 0
			var x: float = a.from
			while x <= a.to:
				var y := 0.2
				while y <= 1.2:
					var o := s.brush(a.tool, Vector3(x, y, 0), Vector3(0, 0, 1), a.rad, a.power)
					pct += o.pct
					rust += o.rust
					y += 0.12
				x += 0.13
			return {"pct": pct, "rust": rust}
		"at":
			return s.at(Vector3(a.p[0], a.p[1], a.p[2]))
		"bubble":
			return s.bubble(SimRng.make(a.state))
		"finish":
			return s.finish(a.tool, a.pct, a.all)
		"paint":
			car.body.paint = a.color
		"repaintable":
			s.repaintable()
	return null

static func _sum(list: Variant) -> int:
	var h := 7
	for v: int in list:
		h = (h * 31 + v) & 0xffffffff
	return h
