extends RefCounted
## Saves: out to text and back, the ones from before a feature existed, and the ones that should be turned away.

const T := preload("res://tests/t.gd")

func _career(days: int) -> Dictionary:
	var g := SimGame.new_game(99)
	for i in days:
		g.cash = 4000
		SimGame.end_day(g)
	return g

## The same types, the same keys in the same order, the same values. Godot can read a number back with its very last digit off.
func _same(a: Variant, b: Variant) -> bool:
	if a is Dictionary:
		return b is Dictionary and a.keys().map(str) == b.keys().map(str) and a.keys().all(func(k: Variant) -> bool: return _same(a[k], b[k]))
	if a is Array:
		return b is Array and a.size() == b.size() and range(a.size()).all(func(i: int) -> bool: return _same(a[i], b[i]))
	if a is int or a is float:
		return (b is int or b is float) and absf(a - b) <= 1e-12 * maxf(1.0, absf(a))
	return typeof(a) == typeof(b) and a == b

func test_there_and_back() -> void:
	var g := _career(12)
	var back := SimSave.open(JSON.parse_string(SimSave.to_text(g)))
	T.check(_same(g, back), "a save comes back as it was, keys in order")
	T.check(back.day is int and back.rng is int and back.cars is Array, "whole numbers are whole again")
	for i in 10:
		for x: Dictionary in [g, back]:
			x.cash = 4000
			SimGame.end_day(x)
	T.check(_same(g, back), "and ten days later both games are still the same")

func test_the_check_likes_real_games() -> void:
	for days in [0, 4, 9, 14, 30]:
		var g := _career(days)
		T.check(SimSave.check(g) == "", "day %d: %s" % [days + 1, SimSave.check(g)])

func test_from_the_browser() -> void:
	var g := _career(9)
	g.listings[0].car.body.map = "QUJD"
	var text := SimSave.to_text(g)
	for x: Array in [["as it is", text], ["with space around it", "\n  %s \n" % text], ["in single quotes", "'%s'" % text], ["as a quoted string", JSON.stringify(text)]]:
		var res := SimSave.from_browser(x[1])
		T.check(res.ok, "%s: %s" % [x[0], res.get("why", "")])
		if res.ok:
			T.check(res.g.day == 10 and res.g.listings[0].car.body.map == SimSave.FROM_BROWSER, "%s: the garage is there, the browser's paint map is not" % x[0])

func test_old_saves() -> void:
	var g := SimGame.new_game(3)
	for k in ["notes", "orders", "orderNext", "rival", "auction"]:
		g.erase(k)
	var res := SimSave.from_browser(SimSave.to_text(g))
	T.check(res.ok, "from before the notebook, orders, Rico and the auction: %s" % res.get("why", ""))
	if res.ok:
		for i in 15:
			res.g.cash = 4000
			SimGame.end_day(res.g)
		T.check(res.g.day == 16 and SimSave.check(res.g) == "", "and it plays on")
	var early := SimGame.new_game(3)
	early.rival.eye = early.listings[0].id
	T.check(SimSave.open(early).rival.eye == null, "Rico is not after a car before Rico has arrived")

func test_turned_away() -> void:
	var good := SimSave.to_text(_career(9))
	for text: String in ["", "null", "hello", good.left(good.length() / 2), "[1,2]", "7", "{\"score\":3}", good.replace("\"v\":1,", "\"v\":2,")]:
		var res := SimSave.from_browser(text)
		T.check(not res.ok and res.why.length() > 20 and res.why.ends_with("."), "refused with a reason: %s" % text.left(30))
	# One thing wrong at a time, anywhere in it.
	var breaks := {
		"no cash": func(g: Dictionary) -> void: g.erase("cash"), "cash in words": func(g: Dictionary) -> void: g.cash = "lots", "no stats": func(g: Dictionary) -> void: g.erase("stats"),
		"a bay that is not there": func(g: Dictionary) -> void: g.bay = 9, "a broken rival": func(g: Dictionary) -> void: g.rival = [], "listings that are not a list": func(g: Dictionary) -> void: g.listings = {},
		"half a day": func(g: Dictionary) -> void: g.day = 2.5, "a car nobody makes": func(g: Dictionary) -> void: g.listings[0].car.model = "spaceship",
		"a fault nobody has": func(g: Dictionary) -> void: g.listings[0].car.signs = {"gremlins": []}, "a car without a body": func(g: Dictionary) -> void: g.listings[1].car.erase("body"),
		"a stranger selling": func(g: Dictionary) -> void: g.listings[0].seller = "nobody", "a tool that does not exist": func(g: Dictionary) -> void: g.tools.append("wand"),
		"no rust": func(g: Dictionary) -> void: g.listings[0].car.body.metrics.erase("rust"), "a garage that went broke": func(g: Dictionary) -> void: g.over = "broke",
	}
	for name: String in breaks:
		var g: Dictionary = JSON.parse_string(good)
		breaks[name].call(g)
		var res := SimSave.from_browser(SimSave.to_text(g))
		T.check(not res.ok and res.why.ends_with("."), "%s should be refused" % name)
