extends RefCounted
## Every dollar has a line, every tool has a reason to be bought, and work on your own cars takes nothing of the day.

const T := preload("res://tests/t.gd")

func _career(options := {}) -> Node:
	var game: Node = (Engine.get_main_loop() as SceneTree).root.get_node("Game")
	game.new_career("Test", {"seed": 7, "tutorial": false}.merged(options, true))
	return game

func _sum(game: Node) -> float:
	return game.extra.book.rows.reduce(func(a: float, r: Dictionary) -> float: return a + float(r.amount), 0.0)

func test_the_book_adds_up() -> void:
	var game := _career()
	game.keep_book()
	var start: float = game.g.cash
	var heard: Array = []
	var listen := func(e: Dictionary) -> void: heard.append(e.duplicate())
	game.paid.connect(listen)
	SimGame.spend(game.g, 22, "Valve cover gasket for the Pico")
	game.keep_book()
	SimGame.earn(game.g, 900, "Sold the Pico")
	game.keep_book()
	game.material("Primer for the Pico", "c1")
	for i in 5:
		game.g.cash -= 0.4
		game.keep_book()
	game.keep_book()
	game.paid.disconnect(listen)
	var rows: Array = game.extra.book.rows
	T.check(rows.size() == 3, "three lines, and the paint is one of them however many strokes it took: %d" % rows.size())
	T.near(_sum(game), game.g.cash - start, "the lines add up to what is gone", 0.01)
	T.near(rows[-1].balance, game.g.cash, "the last line says what is left", 0.01)
	T.check(rows[-1].why == "Primer for the Pico" and rows[-1].car == "c1", "and what it was for: %s" % rows[-1])
	T.check(heard.size() == 7 and heard[0].amount == -22.0 and heard[1].why == "Sold the Pico", "the screen hears of each: %d" % heard.size())
	T.check(rows.all(func(r: Dictionary) -> bool: return r.why != "" and r.day == 1), "no line without a reason or a day")
	game.close()

func test_the_reckoning_adds_up() -> void:
	var game := _career()
	var car := SimCar.create(SimRng.make(3), "pico", "x1", 0.5)
	car.merge({"paid": 800, "spent": 61.0}, true)
	game.charge(car, "parts", 15.0)
	game.charge(car, "material", 32.5)
	var lines := Facts.reckoning(car, 1200.0, 339.0)
	var sum: float = lines.reduce(func(a: float, l: Array) -> float: return a + float(l[1]), 1200.0)
	T.near(sum, 339.0, "what they paid less every line is the profit", 1.0)
	T.check(lines.any(func(l: Array) -> bool: return l[0] == "Other work on it" and l[1] < 0.0), "what nobody wrote down is not hidden: %s" % [lines])
	game.close()

func test_work_takes_no_time_and_is_never_too_late() -> void:
	var game := _career()
	game.g.used = 9.9
	var seen: float = game.untimed(func() -> float:
		var h: float = game.hours_left()
		game.g.used += 3.0
		return h)
	T.check(seen > 5.0, "a repair late in the evening still finds hours: %.1f" % seen)
	T.near(game.g.used, 9.9, "and the clock is where it was")
	game.close()

func test_tools_are_bought_one_by_one() -> void:
	var game := _career({"tutorial": true})
	T.check(Toolkit.has("wash") and not Toolkit.has("grind") and not Toolkit.has("dent"), "a new garage has a hose and a sanding block: %s" % [Toolkit.body()])
	Toolkit.give(Toolkit.KIT)
	T.check(Toolkit.has("spray") and not Toolkit.has("polish"), "the box in the trunk brings the rest of the first car")
	game.g.cash = 50.0
	T.check(not Toolkit.buy("dent").ok, "nothing on credit")
	game.g.cash = 100.0
	T.check(Toolkit.buy("dent").ok and Toolkit.has("dent") and game.g.cash == 15.0, "paid and owned")
	T.check(not Toolkit.buy("dent").ok, "nobody buys two")
	game.extra.erase("body_tools") # a garage from before there was anything to buy
	T.check(Toolkit.has("dent") and Toolkit.has("polish") and Toolkit.has("spray"), "an old garage keeps what it always had")
	for t: Dictionary in Facts.upgrades().tools:
		T.check(String(t.about).length() > 20, "%s says what it is good for" % t.name)
		var id: String = String(t.id).get_slice(":", 1) if ":" in t.id else t.id
		T.check(Lessons.PAGES.has(id), "%s has a page in the handbook" % id)
		T.check(Toolkit.UNLOCKS.has(id), "%s says what it opens up" % id)
	game.close()

func test_the_handbook_knows_real_keys() -> void:
	for q: Array in Lessons.PAGES.keys().map(func(i: String) -> Array: return [i, Lessons.PAGES[i]]) + Lessons.SIMPLE.keys().map(func(i: String) -> Array: return [i, Lessons.SIMPLE[i]]):
		var id: String = q[0]
		var p: Array = q[1]
		T.check(p[2].size() == 3, "%s: what it does, where, and the usual mistake" % id)
		T.check(ResourceLoader.exists("res://ui/icons/%s.svg" % p[1]) or Look.icon(p[1]) != null, "%s: a picture %s" % [id, p[1]])
		for k: Array in p[3]:
			T.check(InputMap.has_action(k[0]), "%s: the key %s exists" % [id, k[0]])

## The first car can be bought and repaired with what a new garage has.
func test_the_first_car_is_within_reach() -> void:
	for seed_: int in [1, 2, 3, 4, 5]:
		var game := _career({"seed": seed_})
		var l: Dictionary = game.g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
		T.check(l.ask + 150 < game.g.cash, "the asking price leaves money for the work: %s of %s" % [l.ask, game.g.cash])
		var asm := Assembly.create(Car.engine_data("pico"))
		T.check(not asm.cure_parts(Tutorial.FAULT).is_empty(), "there is a gasket to change")
		T.check(Toolkit.needs(asm, Repair.toolbox(), Tutorial.FAULT).is_empty(), "and it needs no tool you do not have: %s" % [Toolkit.needs(asm, Repair.toolbox(), Tutorial.FAULT)])
		game.close()

## Agreeing is one button, whatever your own number says. It is there only while the two differ, and not when you cannot pay.
func test_their_number_is_one_click() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	for state: String in ["buy", "poor", "sell"]:
		var d: Dictionary = load("res://ui/preview_data.gd").of("negotiation", state)
		var s: Screen = load("res://ui/screens/negotiation.gd").new()
		tree.root.add_child(s)
		s.open(d)
		await tree.process_frame
		var said: Array = []
		s.action.connect(func(id: String, x: Dictionary) -> void: said.append([id, x]))
		var b: Button = s.find_children("*", "Button", true, false).filter(func(k: Button) -> bool: return k.get_meta("key", "") == "take").front()
		T.check(b.visible and b.text.contains(Look.money(d.theirs)), "%s: the button says what they want: %s" % [state, b.text])
		T.check(b.disabled == (state == "poor"), "%s: and it can be pressed when you have the money" % state)
		if not b.disabled:
			b.pressed.emit()
			T.check(said.size() == 1 and said[0][0] == "offer" and said[0][1].price == float(d.theirs), "%s: it agrees on their number: %s" % [state, said])
		s.queue_free()

## A buyer found something, you answered, and the talk goes on. The screen used to keep the answered question for ever: no click did anything any more.
func test_an_answered_question_goes_away() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var game := _career()
	var g: Dictionary = game.g
	var car: Dictionary = SimCar.create(SimRng.make(5), "pico", "sold1", 0.5)
	car.merge({"paid": 400.0, "spent": 0.0, "price": 1500, "disclosed": [], "status": "sale"}, true)
	g.cars.append(car)
	var visit := {"id": "v1", "carId": car.id, "buyer": SimPeople.BUYERS.keys()[0], "name": "Somebody", "price": 1500, "max": 1400.0,
		"findings": [{"fault": "tires", "label": "Bald tires", "drop": 100.0, "benign": false}]}
	var h := SimPlay.open_sell(g, visit)
	T.check(h.raised != null, "they open with what they found")
	var s: Screen = load("res://ui/screens/negotiation.gd").new()
	tree.root.add_child(s)
	s.open(Facts.talk(h, car, 1500.0))
	await tree.process_frame
	var keys := func() -> Array: return s.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return not b.is_queued_for_deletion()).map(func(b: Button) -> String: return b.get_meta("key", ""))
	T.check("own" in keys.call() and not "offer" in keys.call(), "the screen asks for an answer: %s" % [keys.call()])
	SimPlay.reply(g, h, "own")
	T.check(h.raised == null, "answered")
	s.refresh(Facts.talk(h, car, 1500.0))
	await tree.process_frame
	T.check("offer" in keys.call() and "walk" in keys.call() and not "own" in keys.call(), "and the price is next: %s" % [keys.call()])
	s.queue_free()
	game.close()

## What is lit on a screen is what somebody without any experience presses. It must never be the bad choice.
func _lit(screen: String, d: Dictionary) -> String:
	var tree := Engine.get_main_loop() as SceneTree
	var s: Screen = load("res://ui/screens/%s.gd" % screen).new()
	tree.root.add_child(s)
	s.open(d)
	await tree.process_frame
	var at := tree.root.gui_get_focus_owner()
	var key: String = at.get_meta("key", "") if at else ""
	s.free()
	return key.get_slice(" ", 0)

func test_an_order_says_whether_you_can_get_the_car() -> void:
	var game := _career({"seed": 11})
	var g: Dictionary = game.g
	g.listings = []
	g.cars = []
	g.orders = []
	var o: Dictionary = SimOrders.new_order(g, SimRng.make(3))
	o.miles = 0
	g.orders.append(o)
	var row := func() -> Dictionary: return Facts.orders().offers[0]
	T.check(not row.call().near and "wait" in row.call().where, "none in the paper: %s" % row.call().where)
	T.check(await _lit("orders", Facts.orders()) == "back", "so the light is not on the promise")
	var car: Dictionary = SimCar.create(SimRng.make(5), o.model, "ad1", 0.5)
	g.listings.append({"id": "ad1", "car": car, "ask": g.cash + 9000.0, "seen": false})
	T.check(row.call().dear and not row.call().near, "one you cannot pay: %s" % row.call().where)
	g.listings[0].ask = g.cash * 0.5
	T.check(row.call().near and not row.call().dear, "one you can: %s" % row.call().where)
	T.check(await _lit("orders", Facts.orders()) == "take", "now it is on the order")
	g.listings = []
	g.cars.append(car)
	T.check(row.call().near, "or it is in the garage: %s" % row.call().where)
	game.close()

func test_the_light_at_the_auction() -> void:
	var lot := {"id": "a", "title": "A", "miles": "", "start": 500, "known": "", "done": "", "seen": false, "most": 0}
	var look := {"phase": "look", "minutes": 5, "cash": 2000, "lots": [lot, lot.merged({"id": "b", "seen": true, "most": 900}, true)]}
	T.check(await _lit("auction", look) == "inspect", "look at what you have not seen")
	look.lots[0].merge({"seen": true, "most": 300}, true)
	T.check(await _lit("auction", look) == "start", "then bid")
	var bid := {"phase": "bid", "title": "B", "note": "", "price": 500, "high": "", "count": 0, "next": 550, "jump": 700, "can": true, "most": 900, "line": "", "bidders": [], "proof": []}
	T.check(await _lit("auction", bid) == "bid", "below what it is worth")
	T.check(await _lit("auction", bid.merged({"next": 950}, true)) == "pass", "above it")
	T.check(await _lit("auction", bid.merged({"next": 950, "high": "you", "can": false}, true)) == "bid", "never away from a car that is yours already")

func test_the_free_answer_comes_first() -> void:
	var d := {"role": "sell", "car": "Pico", "name": "Somebody", "title": "", "line": "", "temper": 3, "max_temper": 4, "raised": {"label": "White smoke"}, "replies": ["own", "explain", "deny"], "off": 100}
	T.check(await _lit("negotiation", d) == "explain", "proof costs nothing")
	T.check(await _lit("negotiation", d.merged({"replies": ["own", "deny"]}, true)) == "own", "without it, the honest one")
