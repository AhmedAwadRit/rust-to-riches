extends Node
## The career being played. Holds the dictionary of the rules, saves it, and passes on what the player touches.
## `g` is what the browser game also knew. `extra` is what only this version knows: bolts, paint, where things stand.

signal changed                              ## money, time, cars: whatever a screen may show
signal told(text: String, kind: String)     ## kind: info, good, warn, bad
signal used_thing(node: Node, player: Node)
signal paid(entry: Dictionary)              ## money moved: {n, day, clock, amount, why, car, balance}. The same `n` again: more of the same (paint, stroke by stroke)

const BOOK := 400                           ## so many lines of the cash book are kept

var g := {}
var extra := {}
var id := ""
var title := ""
var free := false                           ## free workshop: no rent, no clock
var practice := ""                          ## a practice garage is never saved. This is the career to go back to
var _dirty := false
var _for := {"why": "", "car": ""}           ## what money that leaves without a line in the ledger is for: see `material`
var _since := 0.0

func active() -> bool:
	return not g.is_empty()

func new_career(name_: String, options := {}) -> void:
	id = Saves.new_id()
	title = name_.strip_edges() if name_.strip_edges() else "The garage"
	free = options.get("free", false)
	practice = options.get("practice", "")
	g = SimGame.new_game(int(options.get("seed", Time.get_unix_time_from_system())))
	extra = {"cars": {}, "played": 0.0, "free": free, "options": options.duplicate()}
	if not free:
		Toolkit.begin()
		if options.get("tutorial", not Settings.get_value("gameplay", "taught", false)):
			extra.tutorial = {"on": true, "step": ""}
		else:
			Toolkit.give(Toolkit.KIT)
	if free:
		g.cash = 250000.0
		for t: String in SimFaults.TOOLS:
			if not g.tools.has(t):
				g.tools.append(t)
		g.bay = SimGame.BAYS.size() - 1
		g.ownsLot = true      # nobody comes for the rent
		if options.has("model"):
			Playground.add(g, options.model, options.get("state", "small"))
	changed.emit()

## A garage copied out of the browser game becomes a new career. Answers "" or what is wrong with it.
func from_browser(text: String) -> String:
	var r := SimSave.from_browser(text)
	if not r.ok:
		return r.why
	id = Saves.new_id()
	title = "From the browser"
	free = false
	practice = ""
	g = r.g
	extra = {"cars": {}, "played": 0.0, "free": false, "options": {}}
	save()
	changed.emit()
	return ""

func load_career(id_: String) -> bool:
	var d := Saves.read(id_)
	if d.is_empty():
		return false
	id = id_
	title = d.meta.get("name", "The garage")
	g = SimSave.open(d.g)
	extra = d.get("native", {})
	extra.merge({"cars": {}, "played": 0.0, "free": false})
	free = extra.free
	practice = ""
	changed.emit()
	return true

## Saves at once. `soon()` waits for a quiet moment.
func save() -> bool:
	if not active():
		return false
	_dirty = false
	_since = 0.0
	if free or practice:
		return true
	return Saves.write(id, {"name": title, "day": g.day, "cash": g.cash, "cars": g.cars.size(), "played": extra.played, "free": free}, g, extra)

func soon() -> void:
	_dirty = true
	if free:
		g.used = 0
	changed.emit()

## Seconds since it was last written, or -1.
func saved_ago() -> int:
	return int(_since)

func close() -> void:
	if active():
		save()
	g = {}
	extra = {}
	id = ""

func _process(dt: float) -> void:
	if active():
		keep_book()
		extra.played += dt
		_since += dt
		if _dirty and _since > 20.0:
			save()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and active():
		save()

## What this version remembers about one car.
func extra_of(car: Dictionary) -> Dictionary:
	if not extra.cars.has(car.id):
		extra.cars[car.id] = {}
	return extra.cars[car.id]

## Paint, primer and filler are paid by the stroke, and the rules write no line for a few cents. This says what they are for from now on.
func material(why: String, car := "") -> void:
	keep_book()
	_for = {"why": why, "car": car}

## Every cent that comes or goes gets a line with its reason and what was left. Whatever the rules wrote into their ledger is taken over,
## and what is missing there is the material of the work in hand. So the lines always add up to what you have.
func keep_book() -> void:
	if not extra.has("book"):
		extra.book = {"rows": [], "seen": g.ledger.size(), "cash": float(g.cash), "n": 0}
	var b: Dictionary = extra.book
	if int(b.seen) == g.ledger.size() and absf(float(b.cash) - float(g.cash)) < 0.005:
		return
	for l: Dictionary in g.ledger.slice(int(b.seen)):
		_book(str(l.get("why", l.get("text", ""))), float(l.get("amount", 0)), "", false)
	b.seen = g.ledger.size()
	var rest := float(g.cash) - float(b.cash)
	if absf(rest) >= 0.005:
		if absf(rest) < 1.0 and rest * float(b.rows[-1].amount if b.rows else 0.0) > 0.0 and _for.why == "": # the ledger counts in whole dollars
			b.rows[-1].amount += rest
			b.rows[-1].balance = g.cash
			b.cash = float(g.cash)
		else:
			_book(_for.why if _for.why else "Material", rest, _for.car, true)

func _book(why: String, amount: float, car: String, more: bool) -> void:
	var b: Dictionary = extra.book
	b.cash = float(b.cash) + amount
	var last: Dictionary = b.rows[-1] if b.rows else {}
	if more and last.get("why", "") == why and last.get("car", "") == car and int(last.get("day", 0)) == int(g.day):
		last.amount += amount
		last.balance = b.cash
	else:
		b.n = int(b.n) + 1
		last = {"n": b.n, "day": int(g.day), "clock": Facts.clock_text(g), "amount": amount, "why": why, "car": car, "balance": b.cash}
		b.rows.append(last)
		if b.rows.size() > BOOK:
			b.rows.pop_front()
	paid.emit(last)

func tell(text: String, kind := "info") -> void:
	if text:
		told.emit(text, kind)

func used(node: Node, player: Node) -> void:
	used_thing.emit(node, player)

func hours_left() -> float:
	return 99.0 if free else SimGame.hours_left(g)

## Work on your own cars takes none of the day: what counts is what your hands do. Only business has hours: sellers, buyers, auctions, orders.
## The rules still count hours for repairs; whatever they do in here leaves the clock where it was, and never says that the day is over.
func untimed(fn: Callable) -> Variant:
	var was: Variant = g.used
	g.used = 0.0
	var r: Variant = fn.call()
	g.used = was
	return r

## Looking at a car before you buy it costs nobody any patience either. The rules count minutes; `clock` (an ad or an auction) keeps what it had.
func unhurried(clock: Dictionary, fn: Callable) -> Variant:
	var was: Variant = clock.get("left")
	clock.left = 1000
	var r: Variant = fn.call()
	clock.left = was
	return r

## What a car has cost you besides its price, by kind: parts, material, help. For the reckoning when it is sold.
func charge(car: Dictionary, kind: String, amount: float) -> void:
	if amount > 0.0:
		var c: Dictionary = extra_of(car).get_or_add("costs", {})
		c[kind] = float(c.get(kind, 0.0)) + amount
