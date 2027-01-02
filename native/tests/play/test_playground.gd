extends RefCounted
## The free workshop: every car on the page can be had in every state, and with two small things wrong anybody can begin at once.

const T := preload("res://tests/t.gd")

func _root() -> Node:
	return (Engine.get_main_loop() as SceneTree).root

func test_every_car_can_be_mended_at_once() -> void:
	var game: Node = _root().get_node("Game")
	for card: Dictionary in Playground.page().cars:
		if card.id == "any":
			continue
		T.check(ResourceLoader.exists(card.picture), "a picture of the %s" % card.name)
		game.new_career("Test", {"free": true, "model": card.id, "state": "small"})
		T.check(game.g.cars.size() == 1, "%s stands in the garage" % card.name)
		var c: Dictionary = game.g.cars[0]
		T.check(c.model == card.id and c.signs.size() == 2 and c.known.proven.size() == 2, "two things, and you know them: %s" % [c.known.proven])
		var car := Car.make(c, game.extra_of(c))
		_root().add_child(car)
		car.add_engine()
		for f: String in Lifeline.SMALL:
			T.check(not car.asm.cure_parts(f).is_empty(), "%s has something to change for %s" % [card.name, f])
			T.check(Toolkit.needs(car.asm, Repair.toolbox(), f).is_empty(), "%s: no tool is missing for %s" % [card.name, f])
		var n := Guide.after(car)
		T.check(n.do in ["engine", "buy_part", "body"], "%s: something to do right away: %s" % [card.name, n.say])
		car.free()
		game.close()
		await (Engine.get_main_loop() as SceneTree).process_frame

func test_the_worse_the_longer() -> void:
	var game: Node = _root().get_node("Game")
	var sum := {"long": 0, "wreck": 0}
	for state: String in sum:
		for i in 8:
			game.new_career("Test", {"free": true, "model": "sedan", "state": state, "seed": i + 3})
			sum[state] += game.g.cars[0].signs.size()
			T.check(game.g.cars[0].known.proven.is_empty(), "nobody tells you")
			game.close()
	T.check(sum.wreck > sum.long and sum.long > 16, "%s" % sum)

func test_four_bays_and_then_one_goes() -> void:
	var game: Node = _root().get_node("Game")
	game.new_career("Test", {"free": true})
	var g: Dictionary = game.g
	T.check(Guide.day(null).do == "pick", "no car: pick one")
	for m: String in ["pico", "brute", "cuneo", "any"]:
		T.check(Playground.goes(g).is_empty(), "there is a place")
		Playground.add(g, m, "small")
	g.cars[2].status = "sale"
	T.check(Playground.goes(g) == g.cars[2], "the one that is for sale makes room")
	var n := Playground.add(g, "loaf", "wreck")
	T.check(g.cars.size() == 4 and n.slot == 2 and not g.cars.any(func(c: Dictionary) -> bool: return c.model == "cuneo"), "in its place: %s" % [g.cars.map(func(c: Dictionary) -> String: return c.model)])
	game.close()
