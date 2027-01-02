extends RefCounted
## Out of money is not out of the game: the landlord waits once, and somebody leaves a car at the door. With the setting off it ends as it used to.

const T := preload("res://tests/t.gd")

func _career(cash: float, day := 3) -> Node:
	var game: Node = (Engine.get_main_loop() as SceneTree).root.get_node("Game")
	game.new_career("Test", {"seed": 7, "tutorial": false})
	game.g.cash = cash
	game.g.day = day
	Settings.set_value("gameplay", "helping_hand", true)
	return game

func _car(game: Node) -> Dictionary:
	var c: Dictionary = SimCar.create(SimRng.make(5), "pico", "own1", 0.5)
	c.merge({"paid": 400.0, "spent": 0.0, "status": "bay"}, true)
	game.g.cars.append(c)
	return c

func test_a_car_at_the_door() -> void:
	var game := _career(40.0)
	var g: Dictionary = game.g
	T.check(Lifeline.stuck(g), "nothing in the paper for $40")
	var d := Lifeline.morning(g)
	T.check(not d.is_empty() and g.cars.size() == 1 and g.cars[0].paid == 0, "a car for nothing: %s" % d.get("text", ""))
	T.check(g.cash == Lifeline.UNDER_THE_SEAT, "and a little for parts: %s" % g.cash)
	T.check(Lifeline.morning(g).is_empty(), "one is enough")
	var c: Dictionary = g.cars[0]
	T.check(c.signs.size() == 2 and c.signs.keys().all(func(f: String) -> bool: return SimCar.part_cost(c, f) < 60), "small faults: %s" % [c.signs])
	T.check(c.known.proven.size() == 2 and SimCar.suspicions(c).is_empty(), "and you were told: %s" % [c.known])
	var n := Car.make(c, game.extra_of(c))
	(Engine.get_main_loop() as SceneTree).root.add_child(n)
	n.add_engine()
	for f: String in Lifeline.SMALL:
		T.check(Toolkit.needs(n.asm, Repair.toolbox(), f).is_empty(), "%s with the tools everybody has: %s" % [f, Toolkit.needs(n.asm, Repair.toolbox(), f)])
	n.free()
	game.close()
	game = _career(1500.0)
	T.check(Lifeline.morning(game.g).is_empty(), "nobody gives a car to somebody with money")
	game.g.cash = 10.0
	_car(game)
	T.check(Lifeline.morning(game.g).is_empty(), "or to somebody with a car")
	game.close()

func test_many_gifts_are_all_worth_it() -> void:
	var game := _career(0.0)
	var g: Dictionary = game.g
	for i in 30:
		g.cars = []
		g.cash = 0.0
		Lifeline.morning(g)
		var c: Dictionary = g.cars[0]
		var as_is := SimPlay.fetch(g, c)
		var mended: Dictionary = c.duplicate(true)
		mended.signs = {}
		mended.known.proven = []
		mended.body.metrics.merge({"dirt": 0.0, "rust": 0.0, "bare": 0.0, "primer": 0.0}, true)
		var then := SimPlay.fetch(g, mended)
		T.check(as_is > 300.0 and then < 2000.0 and then > 1000.0, "enough to go on, and no prize: car %d, %d as it is, %d mended" % [i, as_is, then])
	game.close()

func test_the_landlord_waits_once() -> void:
	var game := _career(100.0, SimGame.RENT_EVERY)
	var g: Dictionary = game.g
	var c := _car(game)
	var rent: float = SimGame.bay_info(g).rent
	T.check(Lifeline.wait_for_rent(g), "not enough for the rent")
	var r := SimGame.end_day(g)
	T.check(g.cash == 0.0 and g.cars.has(c) and not g.over and Lifeline.owed() == rent - 100.0, "the car stays, %s owed" % Lifeline.owed())
	T.check(r.seized == null, "nothing taken")
	SimGame.earn(g, 900, "Sold")
	T.check(Lifeline.settle(g) == rent - 100.0 and Lifeline.owed() == 0.0 and g.cash == 900.0 - rent + 100.0, "it comes off the sale: %s left" % g.cash)
	T.check(Lifeline.settle(g) == 0.0, "once")
	# Still owing when the next rent is due: then a car goes.
	game.extra.owed = 50.0
	g.cash = 20.0
	g.day = SimGame.RENT_EVERY * 2
	T.check(not Lifeline.wait_for_rent(g), "not twice")
	r = SimGame.end_day(g)
	T.check(r.seized != null and Lifeline.owed() == 0.0, "the landlord takes the car")
	game.close()

func test_the_lesson_keeps_its_car() -> void:
	var game := _career(10.0, SimGame.RENT_EVERY)
	var g: Dictionary = game.g
	var c := _car(game)
	game.extra.tutorial = {"on": true, "step": "night"}
	Settings.set_value("gameplay", "helping_hand", false)
	for week in 3:
		g.day = SimGame.RENT_EVERY * (week + 1)
		Lifeline.wait_for_rent(g)
		SimGame.end_day(g)
		T.check(g.cars.has(c) and not g.over, "week %d: the car is still there" % (week + 1))
	T.check(Lifeline.owed() <= SimGame.bay_info(g).rent, "and the debt does not grow: %s" % Lifeline.owed())
	T.check(Lifeline.morning(g).is_empty(), "no second car in the lesson")
	Settings.set_value("gameplay", "helping_hand", true)
	game.close()

func test_no_end_without_a_car_and_money() -> void:
	var game := _career(5.0, SimGame.RENT_EVERY)
	var g: Dictionary = game.g
	Lifeline.wait_for_rent(g)
	SimGame.end_day(g)
	T.check(not g.over, "the garage stays open")
	T.check(not Lifeline.morning(g).is_empty() and g.cars.size() == 1, "with a car in it")
	game.close()

func test_an_old_end_goes_on_and_the_hard_way_still_ends() -> void:
	var game := _career(5.0, SimGame.RENT_EVERY)
	var g: Dictionary = game.g
	Settings.set_value("gameplay", "helping_hand", false)
	T.check(not Lifeline.wait_for_rent(g), "nobody waits")
	SimGame.end_day(g)
	T.check(g.over == "broke" and Lifeline.morning(g).is_empty() and Lifeline.revive(g).is_empty(), "closed")
	Settings.set_value("gameplay", "helping_hand", true)
	T.check(not Lifeline.revive(g).is_empty() and g.over == null and g.cars.size() == 1 and g.cash >= 80.0 and Lifeline.owed() > 0.0, "opened again: %s, owed %s" % [g.cash, Lifeline.owed()])
	game.close()
